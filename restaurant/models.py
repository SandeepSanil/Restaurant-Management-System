from django.db import models


class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    category_name = models.CharField(max_length=100, unique=True)
    description = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "categories"
        ordering = ["category_name"]

    def __str__(self):
        return self.category_name


class MenuItem(models.Model):
    item_id = models.AutoField(primary_key=True)
    item_name = models.CharField(max_length=150)
    category = models.ForeignKey(
        Category,
        models.DO_NOTHING,
        db_column="category_id",
        related_name="menu_items",
        blank=True,
        null=True,
    )
    description = models.CharField(max_length=255, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    availability = models.BooleanField(default=True, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "menu"
        ordering = ["item_name"]

    def __str__(self):
        return self.item_name


class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "customers"
        ordering = ["customer_name"]

    def __str__(self):
        return self.customer_name


class RestaurantOrder(models.Model):
    order_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        Customer,
        models.DO_NOTHING,
        db_column="customer_id",
        related_name="orders",
        blank=True,
        null=True,
    )
    order_date = models.DateTimeField(blank=True, null=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    order_status = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "orders"
        ordering = ["-order_date", "-order_id"]

    def __str__(self):
        return f"Order #{self.order_id}"


class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(
        RestaurantOrder,
        models.DO_NOTHING,
        db_column="order_id",
        related_name="items",
    )
    item = models.ForeignKey(
        MenuItem,
        models.DO_NOTHING,
        db_column="item_id",
        related_name="order_lines",
    )
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = "order_items"

    def __str__(self):
        return f"{self.quantity} × {self.item.item_name}"
