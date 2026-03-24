from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Категории товаров (иерархические)
class Category(models.Model):
    name = models.CharField(max_length=100)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
    
    def __str__(self):
        return self.name

# Поставщики
class Supplier(models.Model):
    name = models.CharField(max_length=255)
    inn = models.CharField(max_length=20)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Поставщик"
        verbose_name_plural = "Поставщики"
    
    def __str__(self):
        return self.name

# Склады
class Warehouse(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Склад"
        verbose_name_plural = "Склады"
    
    def __str__(self):
        return self.name

# Ячейки хранения
class Cell(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    cell_code = models.CharField(max_length=50)  # A1-05
    zone = models.CharField(max_length=50)  # Приемка, Хранение, Отгрузка
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Ячейка"
        verbose_name_plural = "Ячейки"
        unique_together = ['warehouse', 'cell_code']
    
    def __str__(self):
        return f"{self.warehouse.name} {self.cell_code}"

# Товары (базовая карточка)
class Product(models.Model):
    article = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    unit = models.CharField(max_length=20)  # шт, кг, л
    price_purchase = models.DecimalField(max_digits=10, decimal_places=2)
    price_sale = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
    
    def __str__(self):
        return f"{self.article} - {self.name}"

# Модификации товаров (цвет, размер)
class ProductModification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    color = models.CharField(max_length=50, blank=True)
    size = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Модификация"
        verbose_name_plural = "Модификации"
        unique_together = ['product', 'color', 'size']
    
    def __str__(self):
        return f"{self.product.name} {self.color} {self.size}".strip()

# Остатки товаров
class Stock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    modification = models.ForeignKey(ProductModification, on_delete=models.CASCADE, null=True, blank=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    cell = models.ForeignKey(Cell, on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reserved_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Остаток"
        verbose_name_plural = "Остатки"
        unique_together = ['product', 'modification', 'warehouse', 'cell']
    
    def __str__(self):
        return f"{self.product} ({self.quantity})"

# Поступления (документы)
class Receipt(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('posted', 'Проведен'),
        ('cancelled', 'Отменен'),
    ]
    receipt_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    receipt_date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    class Meta:
        verbose_name = "Поступление"
        verbose_name_plural = "Поступления"
    
    def __str__(self):
        return self.receipt_number

# Товары в поступлении
class ReceiptItem(models.Model):
    receipt = models.ForeignKey(Receipt, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    modification = models.ForeignKey(ProductModification, on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    cell = models.ForeignKey(Cell, on_delete=models.PROTECT)
    
    class Meta:
        verbose_name = "Строка поступления"
        verbose_name_plural = "Строки поступления"
    
    def save(self, *args, **kwargs):
        self.total = self.quantity * self.price
        super().save(*args, **kwargs)

# Отгрузки
class Shipment(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('posted', 'Проведен'),
        ('cancelled', 'Отменен'),
    ]
    shipment_number = models.CharField(max_length=50, unique=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    shipment_date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    class Meta:
        verbose_name = "Отгрузка"
        verbose_name_plural = "Отгрузки"
    
    def __str__(self):
        return self.shipment_number

# Товары в отгрузке
class ShipmentItem(models.Model):
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    modification = models.ForeignKey(ProductModification, on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    cell = models.ForeignKey(Cell, on_delete=models.PROTECT)
    
    class Meta:
        verbose_name = "Строка отгрузки"
        verbose_name_plural = "Строки отгрузки"
    
    def save(self, *args, **kwargs):
        self.total = self.quantity * self.price
        super().save(*args, **kwargs)

# Перемещения
class Movement(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Черновик'),
        ('posted', 'Проведен'),
    ]
    movement_number = models.CharField(max_length=50, unique=True)
    from_warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name='moves_from')
    to_warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name='moves_to')
    from_cell = models.ForeignKey(Cell, on_delete=models.PROTECT, related_name='moves_from', null=True)
    to_cell = models.ForeignKey(Cell, on_delete=models.PROTECT, related_name='moves_to', null=True)
    movement_date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    class Meta:
        verbose_name = "Перемещение"
        verbose_name_plural = "Перемещения"
    
    def __str__(self):
        return self.movement_number

# Товары в перемещении
class MovementItem(models.Model):
    movement = models.ForeignKey(Movement, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    modification = models.ForeignKey(ProductModification, on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = "Строка перемещения"
        verbose_name_plural = "Строки перемещения"

# Инвентаризация
class Inventory(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'В процессе'),
        ('completed', 'Завершена'),
    ]
    inventory_number = models.CharField(max_length=50, unique=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    
    class Meta:
        verbose_name = "Инвентаризация"
        verbose_name_plural = "Инвентаризации"
    
    def __str__(self):
        return self.inventory_number

# Товары в инвентаризации
class InventoryItem(models.Model):
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    modification = models.ForeignKey(ProductModification, on_delete=models.PROTECT, null=True, blank=True)
    cell = models.ForeignKey(Cell, on_delete=models.PROTECT)
    system_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    actual_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    difference = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = "Результат инвентаризации"
        verbose_name_plural = "Результаты инвентаризации"
    
    def save(self, *args, **kwargs):
        self.difference = self.actual_quantity - self.system_quantity
        super().save(*args, **kwargs)

# Электронные документы
class ElectronicDocument(models.Model):
    document_name = models.CharField(max_length=255)
    document_type = models.CharField(max_length=50)  # Приходная, Расходная
    document_number = models.CharField(max_length=50)
    receipt = models.ForeignKey(Receipt, on_delete=models.CASCADE, null=True, blank=True)
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, null=True, blank=True)
    counterparty = models.CharField(max_length=255)
    document_date = models.DateTimeField()
    file_path = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Электронный документ"
        verbose_name_plural = "Электронные документы"
        indexes = [models.Index(fields=['document_name', 'document_number', 'counterparty'])]
    
    def __str__(self):
        return self.document_name
