"""
Form classes used inside the admin / Unfold for cleaner validation messages.
The bulk of CRUD happens through the admin so these are intentionally light.
"""
from django import forms
from .models import Customer, Order


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ("first_name", "last_name", "email", "phone",
                  "address", "notes")


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("customer", "order_date", "due_date",
                  "status", "is_urgent", "observations")

    def clean(self):
        cleaned = super().clean()
        order_date = cleaned.get("order_date")
        due_date   = cleaned.get("due_date")
        if order_date and due_date and due_date < order_date:
            raise forms.ValidationError(
                "Due date can't be before the order date.")
        return cleaned
