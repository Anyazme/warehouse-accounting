from django.contrib import admin
from .models import *

admin.site.site_header = "🏭 WMS Система складского учета"
admin.site.site_title = "Складской учет"
admin.site.index_title = "Панель управления складом"

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'created_at')

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'inn', 'phone', 'created_at')

@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'created_at')

@admin.register(Cell)
class CellAdmin(admin.ModelAdmin):
    list_display = ('warehouse', 'cell_code', 'zone', 'created_at')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('article', 'name', 'category', 'price_purchase', 'price_sale', 'unit')
    list_filter = ('category',)
    search_fields = ('article', 'name')

@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'supplier', 'warehouse', 'status', 'receipt_date')

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('shipment_number', 'warehouse', 'status', 'shipment_date')

admin.site.register([
    ProductModification, Stock, ReceiptItem, ShipmentItem,
    Movement, MovementItem, Inventory, InventoryItem, ElectronicDocument
])
