"""
Django Unfold admin configuration.

This is where staff actually do their work day to day. Unfold gives
us a polished sidebar, filters, badges and an admin-side dashboard.
"""
from django.contrib import admin, messages
from django.utils.html import format_html
from django.utils import timezone

from unfold.admin import ModelAdmin, TabularInline, StackedInline
from unfold.contrib.filters.admin import RangeDateFilter, ChoicesDropdownFilter
from unfold.decorators import display

from .models import (
    Customer, Employee, Material, ServiceType,
    Order, Garment, Measurement,
    WorkTicket, StageHistory, TicketMaterial,
    Delivery,
    OrderStatus, ProductionStage, Priority, TicketMode,
)

# Branding
admin.site.site_header  = "Sewing Shop Management"
admin.site.site_title   = "Sewing Shop Admin"
admin.site.index_title  = "Workshop dashboard"


# ---------------------------------------------------------------------------
# Inlines
# ---------------------------------------------------------------------------
class MeasurementInline(StackedInline):
    model = Measurement
    extra = 0
    can_delete = True
    classes = ["collapse"]


class GarmentInline(TabularInline):
    model = Garment
    extra = 1
    fields = ("garment_type", "fabric", "color", "quantity", "unit_price")
    show_change_link = True


class TicketMaterialInline(TabularInline):
    model = TicketMaterial
    extra = 0
    autocomplete_fields = ["material"]


class StageHistoryInline(TabularInline):
    model = StageHistory
    extra = 0
    can_delete = False
    readonly_fields = ("stage", "changed_by", "notes", "changed_at")
    fields = ("stage", "changed_by", "notes", "changed_at")
    ordering = ("-changed_at",)


class DeliveryInline(TabularInline):
    model = Delivery
    extra = 0
    fields = ("delivery_date", "method", "received_by", "staff",
              "missed_pickup", "observations")


# ---------------------------------------------------------------------------
# Customer
# ---------------------------------------------------------------------------
@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ("full_name", "email", "phone", "order_count", "created_at")
    list_filter = (("created_at", RangeDateFilter),)
    search_fields = ("first_name", "last_name", "email", "phone")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("last_name", "first_name")
    fieldsets = (
        ("Contact", {"fields": (("first_name", "last_name"),
                                "email", "phone", "address")}),
        ("Notes",   {"fields": ("notes",)}),
        ("Audit",   {"fields": ("created_at", "updated_at")}),
    )

    @display(description="Orders")
    def order_count(self, obj):
        return obj.orders.count()


# ---------------------------------------------------------------------------
# Employee
# ---------------------------------------------------------------------------
@admin.register(Employee)
class EmployeeAdmin(ModelAdmin):
    list_display = ("__str__", "role", "email", "phone",
                    "active_tickets", "is_active")
    list_filter = ("is_active", "role")
    search_fields = ("first_name", "last_name", "email", "role")

    @display(description="Active tickets")
    def active_tickets(self, obj):
        return obj.work_tickets.exclude(
            current_stage__in=[ProductionStage.READY,
                               ProductionStage.DELIVERED]
        ).count()


# ---------------------------------------------------------------------------
# ServiceType — alteration / repair price catalog
# ---------------------------------------------------------------------------
@admin.register(ServiceType)
class ServiceTypeAdmin(ModelAdmin):
    list_display = ("name", "default_price", "average_minutes",
                    "requires_measurement", "is_active")
    list_filter  = ("is_active", "requires_measurement")
    search_fields = ("name", "description")
    fieldsets = (
        (None, {"fields": ("name", "description",
                            ("default_price", "average_minutes"),
                            ("requires_measurement", "is_active"))}),
    )


# ---------------------------------------------------------------------------
# Material
# ---------------------------------------------------------------------------
@admin.register(Material)
class MaterialAdmin(ModelAdmin):
    list_display = ("name", "color", "stock_quantity", "unit",
                    "cost_per_unit", "low_stock_flag")
    list_filter = ("unit",)
    search_fields = ("name", "color")

    @display(description="Status")
    def low_stock_flag(self, obj):
        if obj.stock_quantity <= 1:
            return format_html(
                '<span style="background:#fee2e2;color:#991b1b;'
                'padding:2px 8px;border-radius:6px;">low</span>'
            )
        return format_html(
            '<span style="background:#dcfce7;color:#166534;'
            'padding:2px 8px;border-radius:6px;">ok</span>'
        )


# ---------------------------------------------------------------------------
# Order
# ---------------------------------------------------------------------------
@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ("id", "customer", "order_date", "due_date",
                    "status_badge", "is_urgent", "garment_count", "overdue_flag")
    list_filter  = (("status", ChoicesDropdownFilter),
                    "is_urgent",
                    ("order_date", RangeDateFilter),
                    ("due_date", RangeDateFilter))
    search_fields = ("id", "customer__first_name", "customer__last_name",
                     "customer__email", "observations")
    autocomplete_fields = ["customer"]
    inlines = [GarmentInline, DeliveryInline]
    date_hierarchy = "order_date"
    actions = ["mark_as_completed", "mark_as_cancelled", "flag_as_urgent"]
    list_per_page = 25

    fieldsets = (
        ("Customer & dates", {"fields": (
            "customer", ("order_date", "due_date"), "is_urgent")}),
        ("Status",      {"fields": ("status",)}),
        ("Observations", {"fields": ("observations",)}),
    )

    @display(description="Status",
             label={
                 OrderStatus.RECEIVED:  "info",
                 OrderStatus.IN_PROD:   "warning",
                 OrderStatus.COMPLETED: "success",
                 OrderStatus.DELIVERED: "success",
                 OrderStatus.CANCELLED: "danger",
             })
    def status_badge(self, obj):
        return obj.status, obj.get_status_display()

    @display(description="Garments")
    def garment_count(self, obj):
        return obj.garments.count()

    @display(description="Overdue", boolean=True)
    def overdue_flag(self, obj):
        return obj.is_overdue

    # ----- Bulk actions used in workflows -----
    @admin.action(description="Mark selected orders as completed")
    def mark_as_completed(self, request, queryset):
        n = queryset.update(status=OrderStatus.COMPLETED)
        self.message_user(request, f"{n} order(s) marked completed.",
                          level=messages.SUCCESS)

    @admin.action(description="Cancel selected orders")
    def mark_as_cancelled(self, request, queryset):
        n = queryset.update(status=OrderStatus.CANCELLED)
        self.message_user(request, f"{n} order(s) cancelled.",
                          level=messages.WARNING)

    @admin.action(description="Flag selected orders as urgent")
    def flag_as_urgent(self, request, queryset):
        n = queryset.update(is_urgent=True)
        self.message_user(request, f"{n} order(s) flagged as urgent.",
                          level=messages.SUCCESS)


# ---------------------------------------------------------------------------
# Garment
# ---------------------------------------------------------------------------
@admin.register(Garment)
class GarmentAdmin(ModelAdmin):
    list_display = ("__str__", "order", "service_type", "fabric", "color",
                    "quantity", "unit_price", "has_photo", "has_ticket")
    list_filter = ("garment_type", "service_type")
    search_fields = ("garment_type", "fabric", "color",
                     "order__id", "order__customer__last_name")
    autocomplete_fields = ["order", "service_type"]
    inlines = [MeasurementInline]
    fieldsets = (
        ("Order", {"fields": ("order",)}),
        ("What it is", {"fields": (
            "service_type",
            ("garment_type", "quantity"),
            "description",
            ("fabric", "color"),
            "design_notes",
            "unit_price",
            "photo",
        )}),
    )

    @display(description="Ticket", boolean=True)
    def has_ticket(self, obj):
        return hasattr(obj, "work_ticket")

    @display(description="Photo", boolean=True)
    def has_photo(self, obj):
        return bool(obj.photo)


# ---------------------------------------------------------------------------
# WorkTicket
# ---------------------------------------------------------------------------
@admin.register(WorkTicket)
class WorkTicketAdmin(ModelAdmin):
    list_display = ("id", "garment", "mode_badge", "stage_badge",
                    "priority_badge", "assigned_to", "due_display",
                    "deadline_flag")
    list_filter = (("mode",          ChoicesDropdownFilter),
                   ("current_stage", ChoicesDropdownFilter),
                   ("priority",      ChoicesDropdownFilter),
                   "assigned_to")
    search_fields = ("id", "garment__garment_type",
                     "garment__order__id",
                     "garment__order__customer__last_name", "notes")
    autocomplete_fields = ["garment", "assigned_to"]
    inlines = [TicketMaterialInline, StageHistoryInline]
    actions = ["advance_to_sewing",     # alteration + bespoke
               "mark_ready",            # alteration + bespoke
               "advance_to_cutting",
               "advance_to_finishing",
               "advance_to_qc"]

    fieldsets = (
        (None, {"fields": ("garment", "assigned_to",
                           ("mode", "priority", "current_stage"),
                           ("deadline", "promised_at"),
                           "notes")}),
    )

    @display(description="Mode",
             label={
                 TicketMode.ALTERATION: "info",
                 TicketMode.BESPOKE:    "warning",
             })
    def mode_badge(self, obj):
        return obj.mode, obj.get_mode_display()

    @display(description="Due")
    def due_display(self, obj):
        if obj.promised_at:
            return obj.promised_at.strftime("%Y-%m-%d %H:%M")
        if obj.deadline:
            return obj.deadline.strftime("%Y-%m-%d")
        return "—"

    @display(description="Stage",
             label={
                 ProductionStage.ORDER_RECEIVED:   "info",
                 ProductionStage.DESIGN_CONFIRMED: "info",
                 ProductionStage.CUTTING:          "warning",
                 ProductionStage.SEWING:           "warning",
                 ProductionStage.FINISHING:        "warning",
                 ProductionStage.QUALITY_CHECK:    "warning",
                 ProductionStage.READY:            "success",
                 ProductionStage.DELIVERED:        "success",
                 ProductionStage.ON_HOLD:          "danger",
             })
    def stage_badge(self, obj):
        return obj.current_stage, obj.get_current_stage_display()

    @display(description="Priority",
             label={
                 Priority.LOW: "info", Priority.MEDIUM: "info",
                 Priority.HIGH: "warning", Priority.RUSH: "danger",
             })
    def priority_badge(self, obj):
        return obj.priority, obj.get_priority_display()

    @display(description="Deadline", boolean=True)
    def deadline_flag(self, obj):
        if not obj.deadline:
            return None
        return obj.deadline >= timezone.localdate()

    # ----- Bulk stage actions -----
    def _bulk_advance(self, request, queryset, stage, label):
        for ticket in queryset:
            ticket.advance_stage(stage, by=None,
                                 notes=f"Bulk transition via admin: {label}")
        self.message_user(request, f"{queryset.count()} ticket(s) → {label}.",
                          level=messages.SUCCESS)

    @admin.action(description="Advance to: cutting")
    def advance_to_cutting(self, request, qs):
        self._bulk_advance(request, qs, ProductionStage.CUTTING, "cutting")

    @admin.action(description="Advance to: sewing")
    def advance_to_sewing(self, request, qs):
        self._bulk_advance(request, qs, ProductionStage.SEWING, "sewing")

    @admin.action(description="Advance to: finishing")
    def advance_to_finishing(self, request, qs):
        self._bulk_advance(request, qs, ProductionStage.FINISHING, "finishing")

    @admin.action(description="Advance to: quality check")
    def advance_to_qc(self, request, qs):
        self._bulk_advance(request, qs, ProductionStage.QUALITY_CHECK, "QC")

    @admin.action(description="Mark ticket: ready for pickup")
    def mark_ready(self, request, qs):
        self._bulk_advance(request, qs, ProductionStage.READY,
                           "ready for pickup")


# ---------------------------------------------------------------------------
# StageHistory (audit table)
# ---------------------------------------------------------------------------
@admin.register(StageHistory)
class StageHistoryAdmin(ModelAdmin):
    list_display = ("ticket", "stage", "changed_by", "changed_at")
    list_filter = (("stage", ChoicesDropdownFilter),
                   ("changed_at", RangeDateFilter))
    search_fields = ("ticket__id", "changed_by__last_name", "notes")
    readonly_fields = ("ticket", "stage", "changed_by", "notes", "changed_at")


# ---------------------------------------------------------------------------
# Delivery
# ---------------------------------------------------------------------------
@admin.register(Delivery)
class DeliveryAdmin(ModelAdmin):
    list_display = ("order", "delivery_date", "method", "received_by",
                    "staff", "missed_pickup")
    list_filter  = ("method", "missed_pickup",
                    ("delivery_date", RangeDateFilter))
    search_fields = ("order__id", "received_by",
                     "order__customer__last_name")
    autocomplete_fields = ["order", "staff"]
