from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from apps.orders.models import Order, OrderItem
from apps.products.models import Product

@staff_member_required
def dashboard_home(request):
    total_sales = Order.objects.filter(paid=True).aggregate(total=Sum('items__price'))['total'] or 0
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    
    # Recent orders
    recent_orders = Order.objects.all()[:10]
    
    # Out of stock or low stock items
    low_stock_products = Product.objects.filter(stock__lte=5)
    
    return render(request, 'dashboard/home.html', {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_products': total_products,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
    })

@staff_member_required
def order_list(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'dashboard/orders.html', {'orders': orders})

@staff_member_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        paid = request.POST.get('paid') == 'on'
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.paid = paid
            order.save()
    return redirect('dashboard:order_list')
