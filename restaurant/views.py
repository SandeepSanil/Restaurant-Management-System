from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, DateField, DateTimeField, F, Func, Q, Sum, Value
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_http_methods, require_POST

from .forms import CategoryForm, CustomerForm, MenuItemForm
from .models import Category, Customer, MenuItem, OrderItem, RestaurantOrder


ORDER_STATUSES = ("Pending", "Preparing", "Completed", "Cancelled")


def _page(request, queryset, per_page=12):
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))


def dashboard(request):
    status_counts = {
        status.lower(): RestaurantOrder.objects.filter(order_status=status).count()
        for status in ("Pending", "Preparing", "Completed")
    }
    context = {
        "menu_count": MenuItem.objects.count(),
        "category_count": Category.objects.count(),
        "customer_count": Customer.objects.count(),
        "order_count": RestaurantOrder.objects.count(),
        "revenue": RestaurantOrder.objects.filter(order_status="Completed").aggregate(
            total=Sum("total_amount")
        )["total"] or Decimal("0.00"),
        "status_counts": status_counts,
        "recent_orders": RestaurantOrder.objects.select_related("customer")[:7],
    }
    return render(request, "restaurant/dashboard.html", context)


@require_http_methods(["GET", "POST"])
def menu_list(request):
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    items = MenuItem.objects.select_related("category").all()
    if query:
        items = items.filter(Q(item_name__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        items = items.filter(category_id=int(category_id))
    return render(request, "restaurant/menu_list.html", {
        "items": _page(request, items),
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category_id,
    })


@require_http_methods(["GET", "POST"])
def menu_create(request):
    form = MenuItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Menu item added.")
        return redirect("restaurant:menu")
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Add menu item", "back_url": "restaurant:menu",
    })


@require_http_methods(["GET", "POST"])
def menu_edit(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    form = MenuItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Menu item updated.")
        return redirect("restaurant:menu")
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Edit menu item", "back_url": "restaurant:menu",
    })


@require_http_methods(["GET", "POST"])
def menu_delete(request, item_id):
    item = get_object_or_404(MenuItem, pk=item_id)
    if request.method == "POST":
        blocked = False
        try:
            with transaction.atomic():
                item = get_object_or_404(MenuItem.objects.select_for_update(), pk=item_id)
                if item.order_lines.exists():
                    blocked = True
                else:
                    item.delete()
        except IntegrityError:
            blocked = True
        if blocked:
            messages.error(request, "This item is part of order history and cannot be deleted.")
            return redirect("restaurant:menu")
        messages.success(request, "Menu item deleted.")
        return redirect("restaurant:menu")
    return render(request, "restaurant/confirm_delete.html", {
        "title": "Delete menu item",
        "object_name": item.item_name,
        "back_url": "restaurant:menu",
    })


@require_http_methods(["GET", "POST"])
def category_list(request):
    categories = Category.objects.annotate(item_count=Count("menu_items")).order_by(
        "category_name", "category_id"
    )
    return render(request, "restaurant/category_list.html", {"categories": _page(request, categories)})


@require_http_methods(["GET", "POST"])
def category_create(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category added.")
        return redirect("restaurant:categories")
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Add category", "back_url": "restaurant:categories",
    })


@require_http_methods(["GET", "POST"])
def category_edit(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Category updated.")
        return redirect("restaurant:categories")
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Edit category", "back_url": "restaurant:categories",
    })


@require_http_methods(["GET", "POST"])
def category_delete(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    if request.method == "POST":
        blocked = False
        try:
            with transaction.atomic():
                category = get_object_or_404(Category.objects.select_for_update(), pk=category_id)
                if category.menu_items.exists():
                    blocked = True
                else:
                    category.delete()
        except IntegrityError:
            blocked = True
        if blocked:
            messages.error(request, "This category still has menu items. Move or delete them before removing it.")
            return redirect("restaurant:categories")
        messages.success(request, "Category deleted.")
        return redirect("restaurant:categories")
    return render(request, "restaurant/confirm_delete.html", {
        "title": "Delete category",
        "object_name": category.category_name,
        "back_url": "restaurant:categories",
    })


@require_http_methods(["GET", "POST"])
def customer_list(request):
    query = request.GET.get("q", "").strip()
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(
            Q(customer_name__icontains=query) | Q(phone__icontains=query)
        )
    customers = customers.annotate(order_count=Count("orders")).order_by(
        "customer_name", "customer_id"
    )
    return render(request, "restaurant/customer_list.html", {
        "customers": _page(request, customers),
        "query": query,
    })


@require_http_methods(["GET", "POST"])
def customer_create(request):
    form = CustomerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Customer added.")
        return redirect("restaurant:customers")
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Add customer", "back_url": "restaurant:customers",
    })


@require_http_methods(["GET", "POST"])
def customer_edit(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)
    form = CustomerForm(request.POST or None, instance=customer)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Customer details updated.")
        return redirect("restaurant:customer_detail", customer_id=customer.customer_id)
    return render(request, "restaurant/form.html", {
        "form": form, "title": "Edit customer", "back_url": "restaurant:customers",
    })


@require_http_methods(["GET", "POST"])
def customer_detail(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)
    return render(request, "restaurant/customer_detail.html", {
        "customer": customer,
        "orders": _page(request, customer.orders.all(), per_page=10),
    })


@require_http_methods(["GET", "POST"])
def customer_delete(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)
    if request.method == "POST":
        blocked = False
        try:
            with transaction.atomic():
                customer = get_object_or_404(Customer.objects.select_for_update(), pk=customer_id)
                if customer.orders.exists():
                    blocked = True
                else:
                    customer.delete()
        except IntegrityError:
            blocked = True
        if blocked:
            messages.error(request, "This customer has order history and cannot be deleted.")
            return redirect("restaurant:customer_detail", customer_id=customer.customer_id)
        messages.success(request, "Customer deleted.")
        return redirect("restaurant:customers")
    return render(request, "restaurant/confirm_delete.html", {
        "title": "Delete customer",
        "object_name": customer.customer_name,
        "back_url": "restaurant:customer_detail",
        "back_args": [customer.customer_id],
    })


@require_http_methods(["GET", "POST"])
def order_list(request):
    orders = RestaurantOrder.objects.select_related("customer").all()
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    date_value = request.GET.get("date", "").strip()
    sort = request.GET.get("sort", "newest")
    if query.isdigit():
        orders = orders.filter(order_id=int(query))
    elif query:
        orders = orders.filter(customer__customer_name__icontains=query)
    if status in ORDER_STATUSES:
        orders = orders.filter(order_status=status)
    if date_value:
        parsed_date = parse_date(date_value)
        if parsed_date:
            orders = orders.filter(order_date__date=parsed_date)
        else:
            messages.error(request, "Enter a valid date.")
    ordering = {
        "newest": ("-order_date", "-order_id"),
        "oldest": ("order_date", "order_id"),
        "amount_high": ("-total_amount", "-order_date"),
        "amount_low": ("total_amount", "-order_date"),
    }.get(sort, ("-order_date", "-order_id"))
    orders = orders.order_by(*ordering)
    return render(request, "restaurant/order_list.html", {
        "orders": _page(request, orders),
        "query": query,
        "status": status,
        "date_value": date_value,
        "sort": sort,
        "statuses": ORDER_STATUSES,
    })


@require_http_methods(["GET", "POST"])
def order_create(request):
    customers = Customer.objects.all()
    menu_items = MenuItem.objects.select_related("category").filter(availability=True)
    error = ""
    if request.method == "POST":
        customer_id = request.POST.get("customer", "").strip()
        try:
            customer = Customer.objects.get(pk=int(customer_id))
        except (ValueError, Customer.DoesNotExist):
            customer = None
            error = "Choose a valid customer."

        quantities = {}
        for key, raw_quantity in request.POST.items():
            if not key.startswith("quantity_"):
                continue
            try:
                item_id = int(key.removeprefix("quantity_"))
                quantity = int(raw_quantity)
            except ValueError:
                error = "Enter a valid quantity for each selected item."
                continue
            if quantity < 0:
                error = "Item quantities cannot be negative."
            elif quantity > 0:
                quantities[item_id] = quantity

        if not quantities:
            error = error or "Add at least one menu item with a quantity greater than zero."

        if not error:
            try:
                with transaction.atomic():
                    available_items = {
                        item.item_id: item
                        for item in MenuItem.objects.select_for_update().filter(
                            item_id__in=quantities,
                            availability=True,
                        )
                    }
                    if set(available_items) != set(quantities):
                        error = "One or more selected items are no longer available."
                    else:
                        line_values = []
                        total = Decimal("0.00")
                        for item_id, quantity in quantities.items():
                            item = available_items[item_id]
                            subtotal = item.price * quantity
                            total += subtotal
                            line_values.append((item, quantity, subtotal))
                        order = RestaurantOrder.objects.create(
                            customer=customer,
                            order_date=timezone.now(),
                            total_amount=total,
                            order_status="Pending",
                        )
                        OrderItem.objects.bulk_create([
                            OrderItem(
                                order=order,
                                item=item,
                                quantity=quantity,
                                price=item.price,
                                subtotal=subtotal,
                            )
                            for item, quantity, subtotal in line_values
                        ])
                if not error:
                    messages.success(request, f"Order #{order.order_id} was placed.")
                    return redirect("restaurant:order_detail", order_id=order.order_id)
            except IntegrityError:
                error = "The order could not be saved because the database rejected one of its references."

    return render(request, "restaurant/order_create.html", {
        "customers": customers,
        "menu_items": menu_items,
        "error": error,
    })


@require_http_methods(["GET", "POST"])
def order_detail(request, order_id):
    order = get_object_or_404(
        RestaurantOrder.objects.select_related("customer"),
        pk=order_id,
    )
    return render(request, "restaurant/order_detail.html", {
        "order": order,
        "items": order.items.select_related("item"),
    })


@require_POST
def order_status_update(request, order_id):
    next_status = request.POST.get("status", "")
    valid_transitions = {
        "Pending": {"Preparing", "Cancelled"},
        "Preparing": {"Completed"},
        "Completed": set(),
        "Cancelled": set(),
    }
    with transaction.atomic():
        order = get_object_or_404(RestaurantOrder.objects.select_for_update(), pk=order_id)
        allowed = valid_transitions.get(order.order_status, set())
        if next_status not in allowed:
            messages.error(request, "That order status change is not allowed.")
        else:
            order.order_status = next_status
            order.save(update_fields=["order_status"])
            messages.success(request, f"Order #{order.order_id} marked {next_status.lower()}.")
    if request.POST.get("next") == "restaurant:kitchen":
        return redirect("restaurant:kitchen")
    return redirect("restaurant:order_detail", order_id=order_id)


@require_http_methods(["GET", "POST"])
def kitchen(request):
    orders = RestaurantOrder.objects.filter(
        order_status__in=("Pending", "Preparing", "Completed")
    ).select_related("customer").prefetch_related("items__item")
    orders = list(orders)
    return render(request, "restaurant/kitchen.html", {
        "kitchen_columns": [
            {
                "name": status,
                "orders": [order for order in orders if order.order_status == status],
            }
            for status in ("Pending", "Preparing", "Completed")
        ],
    })


@require_http_methods(["GET", "POST"])
def invoice(request, order_id):
    order = get_object_or_404(
        RestaurantOrder.objects.select_related("customer"),
        pk=order_id,
    )
    return render(request, "restaurant/invoice.html", {
        "order": order,
        "items": order.items.select_related("item"),
    })


@require_http_methods(["GET", "POST"])
def reports(request):
    completed = RestaurantOrder.objects.filter(order_status="Completed")
    revenue = completed.aggregate(total=Sum("total_amount"))["total"] or Decimal("0.00")
    popular_items = MenuItem.objects.annotate(
        units_sold=Sum("order_lines__quantity")
    ).filter(units_sold__isnull=False).order_by("-units_sold", "item_name")[:8]
    categories = Category.objects.annotate(item_count=Count("menu_items"))
    local_order_time = Func(
        F("order_date"),
        Value("+00:00"),
        Value("+05:30"),
        function="CONVERT_TZ",
        output_field=DateTimeField(),
    )
    daily = (
        RestaurantOrder.objects.annotate(
            day=Func(local_order_time, function="DATE", output_field=DateField())
        )
        .values("day")
        .annotate(
            order_count=Count("order_id"),
            revenue=Sum("total_amount", filter=Q(order_status="Completed")),
        )
        .order_by("-day")[:14]
    )
    monthly = (
        completed.annotate(
            month=Func(
                local_order_time,
                Value("%Y-%m-01"),
                function="DATE_FORMAT",
                output_field=DateField(),
            )
        )
        .values("month")
        .annotate(revenue=Sum("total_amount"), order_count=Count("order_id"))
        .order_by("-month")[:12]
    )
    return render(request, "restaurant/reports.html", {
        "revenue": revenue,
        "order_count": RestaurantOrder.objects.count(),
        "completed_count": completed.count(),
        "popular_items": popular_items,
        "categories": categories,
        "daily": daily,
        "monthly": monthly,
    })

# Create your views here.
