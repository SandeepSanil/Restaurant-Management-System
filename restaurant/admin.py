from django.contrib import admin

from .models import Category, Customer, MenuItem, OrderItem, RestaurantOrder


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("item", "quantity", "price", "subtotal")
    can_delete = False


@admin.register(RestaurantOrder)
class RestaurantOrderAdmin(admin.ModelAdmin):
    list_display = ("order_id", "customer", "order_date", "total_amount", "order_status")
    list_filter = ("order_status", "order_date")
    search_fields = ("order_id", "customer__customer_name")
    inlines = [OrderItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("item_name", "category", "price", "availability")
    list_filter = ("category", "availability")
    search_fields = ("item_name",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("category_name",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    search_fields = ("customer_name", "phone")


admin.site.register(OrderItem)
