from django.shortcuts import render
from apps.products.models import Product, Category

def home(request):
    featured_products = Product.objects.filter(is_featured=True)[:8]
    latest_products = Product.objects.all().order_by('-created_at')[:8]
    categories = Category.objects.filter(parent=None)[:6]
    return render(request, 'home.html', {
        'featured_products': featured_products,
        'latest_products': latest_products,
        'categories': categories,
    })
