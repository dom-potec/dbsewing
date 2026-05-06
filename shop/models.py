"""
Sewing Shop domain models.

The schema is normalized to 3NF and reflects the business workflow:
    Customer -< Order -< Garment -1 Measurement
                              \\-1 WorkTicket -< StageHistory
                                              -< TicketMaterial >- Material
              -< Delivery >- Employee
              \\- Employee (assigned worker per ticket)
"""
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Reference / lookup data
# ---------------------------------------------------------------------------
class OrderStatus(models.TextChoices):
    RECEIVED   = "received",   "Order received"
    IN_PROD    = "production", "In production"
    COMPLETED  = "completed",  "Completed"
    DELIVERED  = "delivered",  "Delivered"
    CANCELLED  = "cancelled",  "Cancelled"


class ProductionStage(models.TextChoices):
    ORDER_RECEIVED   = "order_received",   "Order received"
    DESIGN_CONFIRMED = "design_confirmed", "Design confirmed"
    CUTTING          = "cutting",          "Cutting"
    SEWING           = "sewing",           "Sewing"
    FINISHING        = "finishing",        "Finishing"
    QUALITY_CHECK    = "quality_check",    "Quality check"
    READY            = "ready",            "Ready for pickup"
    DELIVERED        = "delivered",        "Delivered"
    ON_HOLD          = "on_hold",          "On hold (rework / materials)"


class Priority(models.TextChoices):
    LOW    = "low",    "Low"
    MEDIUM = "medium", "Medium"
    HIGH   = "high",   "High"
    RUSH   = "rush",   "Rush"


class DeliveryMethod(models.TextChoices):
    PICKUP   = "pickup",   "In-shop pickup"
    COURIER  = "courier",  "Courier delivery"


class TicketMode(models.TextChoices):
    """How a work ticket is run.

    Alterations skip design / cutting / QC and run a 4-stage pipeline:
        order_received → sewing → ready → delivered
    Bespoke uses the full 9-stage pipeline.
    """
    ALTERATION = "alteration", "Alteration / repair"
    BESPOKE    = "bespoke",    "Bespoke / custom"


# Stage subsets per mode — used by the admin to keep the UX honest.
ALTERATION_STAGES = (
    ProductionStage.ORDER_RECEIVED,
    ProductionStage.SEWING,
    ProductionStage.READY,
    ProductionStage.DELIVERED,
    ProductionStage.ON_HOLD,
)
BESPOKE_STAGES = tuple(s for s, _ in ProductionStage.choices)


# ---------------------------------------------------------------------------
# Core entities
# ---------------------------------------------------------------------------
class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    email      = models.EmailField(max_length=255, blank=True, null=True, unique=True)
    phone      = models.CharField(max_length=30, blank=True, null=True)
    address    = models.TextField(blank=True, null=True)
    notes      = models.TextField(blank=True, null=True,
                                  help_text="Preferences, allergies, fabric likes/dislikes, etc.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Employee(models.Model):
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    role       = models.CharField(max_length=100, blank=True, null=True,
                                  help_text="e.g. tailor, cutter, finisher, manager")
    email      = models.EmailField(max_length=255, blank=True, null=True, unique=True)
    phone      = models.CharField(max_length=30, blank=True, null=True)
    is_active  = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Material(models.Model):
    name           = models.CharField(max_length=200)
    description    = models.TextField(blank=True, null=True)
    color          = models.CharField(max_length=100, blank=True, null=True)
    stock_quantity = models.DecimalField(max_digits=10, decimal_places=2,
                                         default=Decimal("0"),
                                         validators=[MinValueValidator(Decimal("0"))])
    unit           = models.CharField(max_length=30, default="metres",
                                      help_text="e.g. metres, units, rolls")
    cost_per_unit  = models.DecimalField(max_digits=10, decimal_places=2,
                                         blank=True, null=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.color or 'no color'})"


class ServiceType(models.Model):
    """
    Catalog of common alteration / repair services with default prices.

    Front-desk staff pick from this dropdown for routine work like hemming,
    zipper replacement, take-in waist, etc. Avoids re-typing the same
    description and price on every order.
    """
    name                = models.CharField(max_length=150, unique=True)
    description         = models.TextField(blank=True, null=True)
    default_price       = models.DecimalField(max_digits=10, decimal_places=2,
                                              validators=[MinValueValidator(Decimal("0"))])
    average_minutes     = models.PositiveIntegerField(blank=True, null=True,
                          help_text="Used for capacity planning.")
    requires_measurement = models.BooleanField(default=False,
                          help_text="Force the staff to take measurements at intake.")
    is_active           = models.BooleanField(default=True)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} (€{self.default_price})"


class Order(models.Model):
    customer     = models.ForeignKey(Customer, on_delete=models.PROTECT,
                                     related_name="orders")
    order_date   = models.DateField(default=timezone.localdate)
    due_date     = models.DateField(blank=True, null=True)
    status       = models.CharField(max_length=20,
                                    choices=OrderStatus.choices,
                                    default=OrderStatus.RECEIVED)
    is_urgent    = models.BooleanField(default=False)
    observations = models.TextField(blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-order_date", "-id"]
        indexes = [
            models.Index(fields=["status"], name="idx_order_status"),
            models.Index(fields=["due_date"], name="idx_order_due_date"),
        ]

    def __str__(self):
        return f"Order #{self.id} – {self.customer}"

    # ----- Business helpers -----
    @property
    def is_overdue(self):
        if not self.due_date or self.status in {OrderStatus.DELIVERED,
                                                OrderStatus.CANCELLED}:
            return False
        return self.due_date < timezone.localdate()

    @property
    def total_price(self):
        return sum(
            (g.unit_price or Decimal("0")) * g.quantity
            for g in self.garments.all()
        )

    def all_tickets_ready(self):
        """True if every garment has a ticket and every ticket is at READY/DELIVERED."""
        garments = list(self.garments.all())
        if not garments:
            return False
        for g in garments:
            try:
                ticket = g.work_ticket
            except WorkTicket.DoesNotExist:
                return False
            if ticket.current_stage not in (
                ProductionStage.READY, ProductionStage.DELIVERED):
                return False
        return True


class Garment(models.Model):
    order        = models.ForeignKey(Order, on_delete=models.CASCADE,
                                     related_name="garments")
    service_type = models.ForeignKey(ServiceType, on_delete=models.PROTECT,
                                     null=True, blank=True,
                                     related_name="garments",
                                     help_text="Pick from the catalog for "
                                               "routine alterations; leave blank "
                                               "for bespoke work.")
    garment_type = models.CharField(max_length=150,
                                    help_text="e.g. dress, suit jacket, shirt, alteration")
    description  = models.TextField(blank=True, null=True)
    fabric       = models.CharField(max_length=200, blank=True, null=True)
    color        = models.CharField(max_length=100, blank=True, null=True)
    design_notes = models.TextField(blank=True, null=True)
    quantity     = models.PositiveIntegerField(default=1)
    unit_price   = models.DecimalField(max_digits=10, decimal_places=2,
                                       blank=True, null=True)
    photo        = models.ImageField(upload_to="garments/%Y/%m/",
                                     blank=True, null=True,
                                     help_text="Optional photo of the garment "
                                               "at intake — prevents mix-ups.")
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # If a service_type is picked and unit_price is blank, copy the
        # catalog default. Saves the front-desk a step.
        if self.service_type and self.unit_price is None:
            self.unit_price = self.service_type.default_price
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["order_id", "id"]

    def __str__(self):
        return f"{self.garment_type} (order #{self.order_id})"


class Measurement(models.Model):
    """One set of measurements per garment (1:1)."""
    garment          = models.OneToOneField(Garment, on_delete=models.CASCADE,
                                            related_name="measurement")
    bust             = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    waist            = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    hips             = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    shoulder_width   = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    sleeve_length    = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    inseam           = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    body_length      = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    neck             = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    additional_notes = models.TextField(blank=True, null=True)
    measured_at      = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Measurements for {self.garment}"


class WorkTicket(models.Model):
    """A production ticket per garment (1:1)."""
    garment       = models.OneToOneField(Garment, on_delete=models.CASCADE,
                                         related_name="work_ticket")
    assigned_to   = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                      null=True, blank=True,
                                      related_name="work_tickets")
    mode          = models.CharField(max_length=15, choices=TicketMode.choices,
                                     default=TicketMode.BESPOKE,
                                     help_text="Alteration tickets use a "
                                               "shorter 4-stage flow.")
    priority      = models.CharField(max_length=10, choices=Priority.choices,
                                     default=Priority.MEDIUM)
    current_stage = models.CharField(max_length=20,
                                     choices=ProductionStage.choices,
                                     default=ProductionStage.ORDER_RECEIVED)
    deadline      = models.DateField(blank=True, null=True)
    promised_at   = models.DateTimeField(blank=True, null=True,
                                         help_text="Promised pickup date+time "
                                                   "for short alterations.")
    notes         = models.TextField(blank=True, null=True)
    materials     = models.ManyToManyField(Material, through="TicketMaterial",
                                           related_name="tickets")
    created_at    = models.DateTimeField(auto_now_add=True)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["current_stage"], name="idx_ticket_stage"),
            models.Index(fields=["priority"],      name="idx_ticket_priority"),
            models.Index(fields=["mode"],          name="idx_ticket_mode"),
        ]

    @property
    def allowed_stages(self):
        return (ALTERATION_STAGES if self.mode == TicketMode.ALTERATION
                else BESPOKE_STAGES)

    def __str__(self):
        return f"Ticket #{self.id} – {self.garment.garment_type}"

    # ---------- Helpers used by the workflow ----------
    def advance_stage(self, new_stage, *, by=None, notes=""):
        """
        Move the ticket to a new production stage and audit the transition.
        Use this instead of writing to current_stage directly so history is logged.
        """
        if new_stage == self.current_stage:
            return  # no-op
        self.current_stage = new_stage
        self.save(update_fields=["current_stage", "updated_at"])
        StageHistory.objects.create(
            ticket=self, stage=new_stage, changed_by=by, notes=notes
        )


class StageHistory(models.Model):
    """Audit trail of every production stage change (1 ticket : N rows)."""
    ticket     = models.ForeignKey(WorkTicket, on_delete=models.CASCADE,
                                   related_name="history")
    stage      = models.CharField(max_length=20, choices=ProductionStage.choices)
    changed_by = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                   null=True, blank=True,
                                   related_name="stage_changes")
    notes      = models.TextField(blank=True, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]
        verbose_name_plural = "stage history"

    def __str__(self):
        return f"{self.ticket} → {self.get_stage_display()} @ {self.changed_at:%Y-%m-%d}"


class TicketMaterial(models.Model):
    """Through model: which materials were consumed by which ticket."""
    ticket        = models.ForeignKey(WorkTicket, on_delete=models.CASCADE,
                                      related_name="material_usages")
    material      = models.ForeignKey(Material, on_delete=models.PROTECT,
                                      related_name="usages")
    quantity_used = models.DecimalField(max_digits=10, decimal_places=2,
                                        validators=[MinValueValidator(Decimal("0"))])
    notes         = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = [("ticket", "material")]

    def __str__(self):
        return f"{self.material.name}: {self.quantity_used} {self.material.unit}"


class Delivery(models.Model):
    """Pickup / delivery record per order."""
    order         = models.ForeignKey(Order, on_delete=models.CASCADE,
                                      related_name="deliveries")
    delivery_date = models.DateTimeField(blank=True, null=True)
    received_by   = models.CharField(max_length=200, blank=True, null=True,
                                     help_text="Person who collected the order")
    staff         = models.ForeignKey(Employee, on_delete=models.SET_NULL,
                                      null=True, blank=True,
                                      related_name="deliveries_handled")
    method        = models.CharField(max_length=10, choices=DeliveryMethod.choices,
                                     default=DeliveryMethod.PICKUP)
    observations  = models.TextField(blank=True, null=True)
    missed_pickup = models.BooleanField(default=False,
                                        help_text="Customer no-show; will be rescheduled")
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "deliveries"

    def __str__(self):
        when = self.delivery_date.strftime("%Y-%m-%d") if self.delivery_date else "pending"
        return f"Delivery for Order #{self.order_id} ({when})"
