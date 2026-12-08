from django.urls import path

from . import views

app_name = "restaurant"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("menu/", views.menu_list, name="menu"),
    path("menu/add/", views.menu_create, name="menu_create"),
    path("menu/<int:item_id>/edit/", views.menu_edit, name="menu_edit"),
    path("menu/<int:item_id>/delete/", views.menu_delete, name="menu_delete"),
    path("categories/", views.category_list, name="categories"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:category_id>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:category_id>/delete/", views.category_delete, name="category_delete"),
    path("customers/", views.customer_list, name="customers"),
    path("customers/add/", views.customer_create, name="customer_create"),
    path("customers/<int:customer_id>/", views.customer_detail, name="customer_detail"),
    path("customers/<int:customer_id>/edit/", views.customer_edit, name="customer_edit"),
    path("customers/<int:customer_id>/delete/", views.customer_delete, name="customer_delete"),
    path("orders/", views.order_list, name="orders"),
    path("orders/new/", views.order_create, name="order_create"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("orders/<int:order_id>/status/", views.order_status_update, name="order_status_update"),
    path("orders/<int:order_id>/invoice/", views.invoice, name="invoice"),
    path("kitchen/", views.kitchen, name="kitchen"),
    path("reports/", views.reports, name="reports"),
]
