"""
Initial schema migration.

Hand-written here so the project can be unpacked and run without first
running `makemigrations`. Mirrors the SQL in sewing_shop_schema.sql.
"""
from decimal import Decimal
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Customer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(max_length=100)),
                ("last_name", models.CharField(max_length=100)),
                ("email", models.EmailField(blank=True, max_length=255, null=True, unique=True)),
                ("phone", models.CharField(blank=True, max_length=30, null=True)),
                ("address", models.TextField(blank=True, null=True)),
                ("notes", models.TextField(blank=True, null=True,
                    help_text="Preferences, allergies, fabric likes/dislikes, etc.")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["last_name", "first_name"]},
        ),
        migrations.CreateModel(
            name="Employee",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(max_length=100)),
                ("last_name", models.CharField(max_length=100)),
                ("role", models.CharField(blank=True, max_length=100, null=True,
                    help_text="e.g. tailor, cutter, finisher, manager")),
                ("email", models.EmailField(blank=True, max_length=255, null=True, unique=True)),
                ("phone", models.CharField(blank=True, max_length=30, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["last_name", "first_name"]},
        ),
        migrations.CreateModel(
            name="Material",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
                ("description", models.TextField(blank=True, null=True)),
                ("color", models.CharField(blank=True, max_length=100, null=True)),
                ("stock_quantity", models.DecimalField(
                    decimal_places=2, default=Decimal("0"), max_digits=10,
                    validators=[django.core.validators.MinValueValidator(Decimal("0"))])),
                ("unit", models.CharField(default="metres", max_length=30,
                    help_text="e.g. metres, units, rolls")),
                ("cost_per_unit", models.DecimalField(blank=True, decimal_places=2,
                                                     max_digits=10, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Order",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("order_date", models.DateField(default=django.utils.timezone.localdate)),
                ("due_date", models.DateField(blank=True, null=True)),
                ("status", models.CharField(
                    choices=[("received","Order received"),("production","In production"),
                             ("completed","Completed"),("delivered","Delivered"),
                             ("cancelled","Cancelled")],
                    default="received", max_length=20)),
                ("is_urgent", models.BooleanField(default=False)),
                ("observations", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                               related_name="orders", to="shop.customer")),
            ],
            options={
                "ordering": ["-order_date", "-id"],
                "indexes": [
                    models.Index(fields=["status"], name="idx_order_status"),
                    models.Index(fields=["due_date"], name="idx_order_due_date"),
                ],
            },
        ),
        migrations.CreateModel(
            name="Garment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("garment_type", models.CharField(max_length=150,
                    help_text="e.g. dress, suit jacket, shirt, alteration")),
                ("description", models.TextField(blank=True, null=True)),
                ("fabric", models.CharField(blank=True, max_length=200, null=True)),
                ("color", models.CharField(blank=True, max_length=100, null=True)),
                ("design_notes", models.TextField(blank=True, null=True)),
                ("quantity", models.PositiveIntegerField(default=1)),
                ("unit_price", models.DecimalField(blank=True, decimal_places=2,
                                                   max_digits=10, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                            related_name="garments", to="shop.order")),
            ],
            options={"ordering": ["order_id", "id"]},
        ),
        migrations.CreateModel(
            name="Measurement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("bust", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("waist", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("hips", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("shoulder_width", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("sleeve_length", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("inseam", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("body_length", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("neck", models.DecimalField(blank=True, decimal_places=2, max_digits=6, null=True)),
                ("additional_notes", models.TextField(blank=True, null=True)),
                ("measured_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("garment", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                                                 related_name="measurement", to="shop.garment")),
            ],
        ),
        migrations.CreateModel(
            name="WorkTicket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("priority", models.CharField(
                    choices=[("low","Low"),("medium","Medium"),("high","High"),("rush","Rush")],
                    default="medium", max_length=10)),
                ("current_stage", models.CharField(
                    choices=[("order_received","Order received"),
                             ("design_confirmed","Design confirmed"),
                             ("cutting","Cutting"),("sewing","Sewing"),
                             ("finishing","Finishing"),("quality_check","Quality check"),
                             ("ready","Ready for pickup"),("delivered","Delivered"),
                             ("on_hold","On hold (rework / materials)")],
                    default="order_received", max_length=20)),
                ("deadline", models.DateField(blank=True, null=True)),
                ("notes", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("assigned_to", models.ForeignKey(blank=True, null=True,
                                on_delete=django.db.models.deletion.SET_NULL,
                                related_name="work_tickets", to="shop.employee")),
                ("garment", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                                                  related_name="work_ticket", to="shop.garment")),
            ],
            options={
                "ordering": ["-id"],
                "indexes": [
                    models.Index(fields=["current_stage"], name="idx_ticket_stage"),
                    models.Index(fields=["priority"], name="idx_ticket_priority"),
                ],
            },
        ),
        migrations.CreateModel(
            name="StageHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("stage", models.CharField(max_length=20, choices=[
                    ("order_received","Order received"),("design_confirmed","Design confirmed"),
                    ("cutting","Cutting"),("sewing","Sewing"),
                    ("finishing","Finishing"),("quality_check","Quality check"),
                    ("ready","Ready for pickup"),("delivered","Delivered"),
                    ("on_hold","On hold (rework / materials)")])),
                ("notes", models.TextField(blank=True, null=True)),
                ("changed_at", models.DateTimeField(auto_now_add=True)),
                ("changed_by", models.ForeignKey(blank=True, null=True,
                                on_delete=django.db.models.deletion.SET_NULL,
                                related_name="stage_changes", to="shop.employee")),
                ("ticket", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                              related_name="history", to="shop.workticket")),
            ],
            options={"ordering": ["-changed_at"], "verbose_name_plural": "stage history"},
        ),
        migrations.CreateModel(
            name="TicketMaterial",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("quantity_used", models.DecimalField(decimal_places=2, max_digits=10,
                    validators=[django.core.validators.MinValueValidator(Decimal("0"))])),
                ("notes", models.TextField(blank=True, null=True)),
                ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                                related_name="usages", to="shop.material")),
                ("ticket", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                              related_name="material_usages", to="shop.workticket")),
            ],
            options={"unique_together": {("ticket", "material")}},
        ),
        migrations.AddField(
            model_name="workticket",
            name="materials",
            field=models.ManyToManyField(related_name="tickets",
                                         through="shop.TicketMaterial",
                                         to="shop.material"),
        ),
        migrations.CreateModel(
            name="Delivery",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("delivery_date", models.DateTimeField(blank=True, null=True)),
                ("received_by", models.CharField(blank=True, max_length=200, null=True,
                    help_text="Person who collected the order")),
                ("method", models.CharField(
                    choices=[("pickup","In-shop pickup"),("courier","Courier delivery")],
                    default="pickup", max_length=10)),
                ("observations", models.TextField(blank=True, null=True)),
                ("missed_pickup", models.BooleanField(default=False,
                    help_text="Customer no-show; will be rescheduled")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                             related_name="deliveries", to="shop.order")),
                ("staff", models.ForeignKey(blank=True, null=True,
                            on_delete=django.db.models.deletion.SET_NULL,
                            related_name="deliveries_handled", to="shop.employee")),
            ],
            options={"ordering": ["-id"], "verbose_name_plural": "deliveries"},
        ),
    ]
