"""
Signals that automate business rules:

* When the first work ticket is created for an Order, the Order moves
  from "received" to "production".
* When a WorkTicket is created, an initial StageHistory row is recorded.
* When ALL tickets of an order reach READY/DELIVERED, the Order is marked completed.
* When a Delivery is saved with a delivery_date, the Order is marked delivered
  and all its tickets are pushed to the DELIVERED stage.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import (
    Delivery, Order, OrderStatus, ProductionStage,
    StageHistory, WorkTicket,
)


@receiver(post_save, sender=WorkTicket)
def workticket_created(sender, instance, created, **kwargs):
    if not created:
        return
    # initial audit row
    StageHistory.objects.create(
        ticket=instance,
        stage=instance.current_stage,
        notes="Ticket created.",
    )
    # bump the order to "production" if it's still at "received"
    order = instance.garment.order
    if order.status == OrderStatus.RECEIVED:
        order.status = OrderStatus.IN_PROD
        order.save(update_fields=["status", "updated_at"])


@receiver(post_save, sender=WorkTicket)
def maybe_complete_order(sender, instance, created, **kwargs):
    if created:
        return
    order = instance.garment.order
    if order.status in (OrderStatus.COMPLETED, OrderStatus.DELIVERED,
                        OrderStatus.CANCELLED):
        return
    if order.all_tickets_ready():
        order.status = OrderStatus.COMPLETED
        order.save(update_fields=["status", "updated_at"])


@receiver(post_save, sender=Delivery)
def delivery_completed(sender, instance, created, **kwargs):
    """When a delivery actually happens, close out the order + tickets."""
    if instance.delivery_date is None or instance.missed_pickup:
        return
    order = instance.order
    if order.status != OrderStatus.DELIVERED:
        order.status = OrderStatus.DELIVERED
        order.save(update_fields=["status", "updated_at"])
    for garment in order.garments.all():
        try:
            ticket = garment.work_ticket
        except WorkTicket.DoesNotExist:
            continue
        if ticket.current_stage != ProductionStage.DELIVERED:
            ticket.advance_stage(
                ProductionStage.DELIVERED,
                by=instance.staff,
                notes="Order delivered to customer.",
            )
