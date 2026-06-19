from django.shortcuts import render, get_list_or_404, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Product, Category, Review

def product_list(request):
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    discount_filter = request.GET.get('discount')
    sort_by = request.GET.get('sort', '-created_at')
    
    products = Product.objects.all()
    categories = Category.objects.filter(parent=None)

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    if discount_filter == 'true':
        products = products.filter(preferred=True)

    if category_slug:
        category = Category.objects.filter(slug=category_slug).first()
        if category:
            category_ids = [category.id] + list(category.children.values_list('id', flat=True))
            products = products.filter(category_id__in=category_ids)
        else:
            products = products.none()

    # Allowed sorting options
    allowed_sort = ['price', '-price', '-created_at']
    if sort_by in allowed_sort:
        products = products.order_by(sort_by)

    return render(request, 'products/list.html', {
        'products': products,
        'categories': categories,
        'selected_category': category_slug,
        'query': query,
        'sort_by': sort_by,
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    reviews = product.reviews.all().order_by('-created_at')
    
    # Calculate average rating
    avg_rating = 0
    if reviews.exists():
        avg_rating = sum(r.rating for r in reviews) / reviews.count()

    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    
    return render(request, 'products/detail.html', {
        'product': product,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'related_products': related_products,
    })

@login_required
def add_review(request, slug):
    product = get_object_or_404(Product, slug=slug)
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        if rating and comment:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=int(rating),
                comment=comment
            )
            messages.success(request, "Your review has been added!")
        else:
            messages.error(request, "Please fill in all fields.")
    return redirect('products:detail', slug=product.slug)
