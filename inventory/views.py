from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Product, Stock, Receipt, Warehouse

@login_required
def dashboard(request):
    user = request.user
    
    # Проверяем роль пользователя
    is_cladovshik = user.groups.filter(name='warehouse_employee').exists()
    is_admin = user.groups.filter(name='administrator').exists()
    
    context = {
        'is_cladovshik': is_cladovshik,
        'is_admin': is_admin,
    }
    
    if is_cladovshik:
        # КЛАДОВЩИК — только операции склада
        warehouse = Warehouse.objects.first()
        context.update({
            'warehouse': warehouse,
            'low_stock': Stock.objects.filter(quantity__lte=10)[:5] if warehouse else [],
        })
    else:
        # АДМИН — статистика и справочники
        context.update({
            'stats': {
                'products': Product.objects.count(),
                'warehouses': Warehouse.objects.count(),
                'receipts': Receipt.objects.count(),
            }
        })
    
    return render(request, 'dashboard.html', context)
