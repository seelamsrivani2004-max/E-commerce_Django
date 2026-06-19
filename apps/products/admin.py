from decimal import Decimal, InvalidOperation

from django import forms
from django.contrib import admin, messages
from django.contrib.admin import AdminSite
from django.contrib.admin.views.decorators import staff_member_required
from django.core.files.base import ContentFile
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.text import slugify
from urllib.request import urlopen

from .models import Category, Product, ProductImage, Review


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class BulkProductUploadForm(forms.Form):
    products_text = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 10,
            'class': 'vLargeTextField',
            'placeholder': 'Name,Price,Stock,Category,Image URL\nExample: iPhone 15,70000,10,Mobile,https://example.com/iphone.jpg'
        }),
        label='Products (one per line)',
        help_text='Use commas or pipes. Image URL is optional.',
    )


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'parent')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'discount_percent', 'preferred', 'stock', 'category', 'image_thumb', 'is_featured')
    list_editable = ('discount_percent', 'preferred')
    list_filter = ('category', 'is_featured', 'preferred')
    search_fields = ('name', 'category__name')
    ordering = ('-created_at',)
    list_per_page = 20
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    change_list_template = 'admin/products/product/change_list.html'
    fieldsets = (
        ('Basic product details', {
            'fields': ('name', 'slug', 'category', 'price', 'discount_percent', 'preferred', 'stock', 'is_featured')
        }),
        ('Media & description', {
            'fields': ('image', 'description')
        }),
    )

    @admin.display(description='Image')
    def image_thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit:cover; border-radius:6px;" />', obj.image.url)
        return '—'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('bulk-upload/', self.admin_site.admin_view(self.bulk_upload_view), name='products_product_bulk_upload'),
        ]
        return custom_urls + urls

    def bulk_upload_view(self, request):
        if request.method == 'POST':
            form = BulkProductUploadForm(request.POST)
            if form.is_valid():
                created = 0
                errors = []
                raw_lines = form.cleaned_data['products_text'].splitlines()

                for line in raw_lines:
                    line = line.strip()
                    if not line:
                        continue

                    parts = [part.strip() for part in line.replace('|', ',').split(',')]
                    if len(parts) < 4:
                        errors.append(f'Invalid row: {line}')
                        continue

                    name = parts[0]
                    price_text = parts[1]
                    stock_text = parts[2]
                    category_name = parts[3]
                    image_url = parts[4] if len(parts) > 4 else ''

                    try:
                        price = Decimal(price_text)
                        stock = int(stock_text)
                    except (InvalidOperation, ValueError):
                        errors.append(f'Invalid price/stock: {line}')
                        continue

                    category, _ = Category.objects.get_or_create(
                        name=category_name,
                        defaults={'slug': slugify(category_name) or 'category'}
                    )

                    product = Product.objects.create(
                        name=name,
                        slug=slugify(name) or f'product-{created + 1}',
                        description='',
                        price=price,
                        stock=stock,
                        category=category,
                        is_featured=False,
                    )

                    if image_url:
                        try:
                            image_data = urlopen(image_url).read()
                            product.image.save(f"{slugify(name) or 'product'}-image.jpg", ContentFile(image_data), save=True)
                        except Exception as exc:
                            errors.append(f'Image download failed for {name}: {exc}')

                    created += 1

                if created:
                    messages.success(request, f'Added {created} products successfully.')
                if errors:
                    messages.warning(request, 'Some rows were skipped: ' + '; '.join(errors[:5]))

                return redirect('admin:products_product_changelist')

        else:
            form = BulkProductUploadForm()

        context = {
            **self.admin_site.each_context(request),
            'title': 'Bulk Upload Products',
            'form': form,
            'opts': self.model._meta,
            'app_label': self.model._meta.app_label,
        }
        return TemplateResponse(request, 'admin/products/product/bulk_upload.html', context)


admin.site.register(Review)
