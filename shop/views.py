"""
Front-end dashboard view (in addition to the Unfold admin).

Provides operational reporting that's required by the spec:
    * pending orders
    * orders in production
    * overdue orders
    * completed orders
    * ticket status summary
    * customer order history
"""
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from .models import (
    Customer, Order, WorkTicket,
    OrderStatus, ProductionStage,
)


@login_required
def dashboard(request):
    today = timezone.localdate()

    pending_qs    = Order.objects.filter(status=OrderStatus.RECEIVED)
    in_prod_qs    = Order.objects.filter(status=OrderStatus.IN_PROD)
    completed_qs  = Order.objects.filter(status=OrderStatus.COMPLETED)
    delivered_qs  = Order.objects.filter(status=OrderStatus.DELIVERED)
    overdue_qs    = Order.objects.filter(due_date__lt=today).exclude(
        status__in=[OrderStatus.DELIVERED, OrderStatus.CANCELLED])

    ticket_summary = (
        WorkTicket.objects
        .values("current_stage")
        .annotate(n=Count("id"))
        .order_by("current_stage")
    )

    top_customers = (
        Customer.objects
        .annotate(n=Count("orders"))
        .filter(n__gt=0)
        .order_by("-n")[:5]
    )

    context = {
        "today": today,
        "kpis": {
            "pending":    pending_qs.count(),
            "production": in_prod_qs.count(),
            "completed":  completed_qs.count(),
            "delivered":  delivered_qs.count(),
            "overdue":    overdue_qs.count(),
        },
        "overdue_orders": overdue_qs.select_related("customer")[:10],
        "in_production":  in_prod_qs.select_related("customer")[:10],
        "ticket_summary": list(ticket_summary),
        "stage_choices":  dict(ProductionStage.choices),
        "top_customers":  top_customers,
    }
    return render(request, "shop/dashboard.html", context)
