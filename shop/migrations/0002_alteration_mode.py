"""
Adds the alteration / service-catalog mode.

Changes:
  + new table shop_servicetype
  + shop_garment.service_type_id  (FK → shop_servicetype, nullable)
  + shop_garment.photo            (image upload, nullable)
  + shop_workticket.mode          (alteration / bespoke, default 'bespoke')
  + shop_workticket.promised_at   (datetime, nullable)
  + index idx_ticket_mode on shop_workticket(mode)
"""
from decimal import Decimal
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ServiceType",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True,
                                            serialize=False, verbose_name="ID")),
                ("name",                 models.CharField(max_length=150, unique=True)),
                ("description",          models.TextField(blank=True, null=True)),
                ("default_price",        models.DecimalField(
                    max_digits=10, decimal_places=2,
                    validators=[django.core.validators.MinValueValidator(Decimal("0"))])),
                ("average_minutes",      models.PositiveIntegerField(blank=True, null=True,
                    help_text="Used for capacity planning.")),
                ("requires_measurement", models.BooleanField(default=False,
                    help_text="Force the staff to take measurements at intake.")),
                ("is_active",            models.BooleanField(default=True)),
                ("created_at",           models.DateTimeField(auto_now_add=True)),
                ("updated_at",           models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AddField(
            model_name="garment",
            name="service_type",
            field=models.ForeignKey(blank=True, null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="garments", to="shop.servicetype",
                help_text="Pick from the catalog for routine alterations; "
                          "leave blank for bespoke work."),
        ),
        migrations.AddField(
            model_name="garment",
            name="photo",
            field=models.ImageField(blank=True, null=True,
                upload_to="garments/%Y/%m/",
                help_text="Optional photo of the garment at intake — "
                          "prevents mix-ups."),
        ),
        migrations.AddField(
            model_name="workticket",
            name="mode",
            field=models.CharField(max_length=15, default="bespoke",
                choices=[("alteration", "Alteration / repair"),
                         ("bespoke",    "Bespoke / custom")],
                help_text="Alteration tickets use a shorter 4-stage flow."),
        ),
        migrations.AddField(
            model_name="workticket",
            name="promised_at",
            field=models.DateTimeField(blank=True, null=True,
                help_text="Promised pickup date+time for short alterations."),
        ),
        migrations.AddIndex(
            model_name="workticket",
            index=models.Index(fields=["mode"], name="idx_ticket_mode"),
        ),
    ]
