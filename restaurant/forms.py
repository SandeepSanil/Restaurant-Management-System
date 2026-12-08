from django import forms

from .models import Category, Customer, MenuItem


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "checkbox-input"
            else:
                field.widget.attrs["class"] = "form-control"


class CategoryForm(StyledModelForm):
    class Meta:
        model = Category
        fields = ["category_name", "description"]
        labels = {"category_name": "Category name"}
        widgets = {
            "category_name": forms.TextInput(attrs={"placeholder": "e.g. Starters"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "A short description"}),
        }


class MenuItemForm(StyledModelForm):
    price = forms.DecimalField(
        min_value=0,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
    )

    class Meta:
        model = MenuItem
        fields = ["item_name", "category", "description", "price", "availability"]
        labels = {"item_name": "Item name", "availability": "Available to order"}
        widgets = {
            "item_name": forms.TextInput(attrs={"placeholder": "e.g. Grilled vegetable bowl"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Describe this menu item"}),
        }


class CustomerForm(StyledModelForm):
    class Meta:
        model = Customer
        fields = ["customer_name", "phone", "email", "address"]
        labels = {"customer_name": "Full name"}
        widgets = {
            "customer_name": forms.TextInput(attrs={"placeholder": "Customer name"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone number"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email address"}),
            "address": forms.Textarea(attrs={"rows": 3, "placeholder": "Address"}),
        }
