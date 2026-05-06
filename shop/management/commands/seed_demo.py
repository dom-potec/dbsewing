"""
Populate the database with realistic demo data so a marker can run the project
in seconds.

Usage:
    python manage.py seed_demo
    python manage.py seed_demo --reset       # wipes existing data first
"""
from datetime import date, datetime, timedelta
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from shop.models import (
    Customer, Employee, Material, ServiceType,
    Order, Garment, Measurement,
    WorkTicket, StageHistory, TicketMaterial,
    Delivery,
    OrderStatus, ProductionStage, Priority, DeliveryMethod, TicketMode,
)

random.seed(42)


CUSTOMERS = [
    ("Maria",   "Popescu",   "maria.popescu@example.com",   "+40 723 111 222",
     "Str. Lalelelor 12, Bucharest",
     "Prefers natural fabrics. Allergic to wool blends."),
    ("Ion",     "Ionescu",   "ion.ionescu@example.com",     "+40 745 333 444",
     "Str. Brașovului 8, Cluj-Napoca",
     "Standard fit, slightly tapered."),
    ("Andreea", "Dumitrescu","andreea.d@example.com",       "+40 712 555 666",
     "Bd. Unirii 33, Bucharest",
     "Vegan-only fabrics please."),
    ("Vlad",    "Stanescu",  "vlad.s@example.com",          "+40 731 777 888",
     "Calea Floreasca 100, Bucharest", ""),
    ("Elena",   "Marin",     "elena.marin@example.com",     "+40 720 999 000",
     "Str. Mihai Eminescu 5, Iași",
     "Prefers neutral colors. Short turnaround when possible."),
    ("Mihai",   "Radu",      "mihai.radu@example.com",      "+40 734 121 314",
     "Aleea Castanilor 2, Timișoara",
     "Suit jacket — left shoulder slightly higher."),
    ("Ana",     "Pintilie",  "ana@pintilie4.ro",            "+40 700 000 000",
     "Str. Demo 1, Bucharest",
     "Project owner — demo customer."),
    ("Cristina","Voicu",     "cristina.v@example.com",      "+40 733 224 466",
     "Str. Garoafelor 7, Brașov", ""),
]

EMPLOYEES = [
    ("Diana",    "Stoica",    "tailor",     "diana.s@sewingshop.ro"),
    ("Andrei",   "Munteanu",  "cutter",     "andrei.m@sewingshop.ro"),
    ("Raluca",   "Iancu",     "finisher",   "raluca.i@sewingshop.ro"),
    ("George",   "Petrescu",  "QC inspector","george.p@sewingshop.ro"),
    ("Florin",   "Vasilescu", "manager",    "florin.v@sewingshop.ro"),
]

MATERIALS = [
    ("Cotton poplin",        "Light cotton, 120 g/m²",        "white",   45,  "metres", "32.50"),
    ("Wool gabardine",       "Medium-weight wool",            "navy",    28,  "metres", "78.00"),
    ("Silk charmeuse",       "Soft silk, lining grade",       "ivory",   12,  "metres","160.00"),
    ("Linen",                "Natural linen, 180 g/m²",       "beige",   33,  "metres", "55.00"),
    ("Polyester thread",     "All-purpose thread spool",      "assorted",80,  "units",  "  4.50"),
    ("Buttons (horn)",       "Real horn buttons, 18 mm",      "brown",  500,  "units",  "  1.20"),
    ("Zippers (invisible)",  "20 cm invisible zipper",        "black",  120,  "units",  "  6.00"),
    ("Lining viscose",       "Soft viscose lining",           "grey",    40,  "metres", "22.00"),
]

SERVICE_TYPES = [
    # name,                       price, mins, requires_measurement, description
    ("Hem trousers",                 15,   30, False, "Shorten or re-hem trouser legs."),
    ("Hem skirt / dress",            18,   40, False, "Shorten skirt or dress hem."),
    ("Take in waist (trousers)",     22,   45, True,  "Take in trouser waistband for a snugger fit."),
    ("Take in dress (sides)",        30,   60, True,  "Take in dress along the side seams."),
    ("Replace zipper (trousers)",    20,   40, False, "Standard YKK zipper replacement."),
    ("Replace zipper (dress)",       28,   60, False, "Invisible zipper replacement."),
    ("Shorten sleeves (jacket)",     25,   45, True,  "Shorten jacket sleeves and reset cuff."),
    ("Replace lining (jacket)",      55,  120, False, "Full lining replacement."),
    ("Patch / mend tear",            12,   20, False, "Hand-mend small tears and snags."),
    ("Custom-made garment (intake)", 150,  60, True,  "Bespoke intake — quote varies."),
]


GARMENT_PRESETS = [
    {"garment_type": "Wedding dress",  "fabric": "Silk charmeuse", "color": "ivory",
     "design_notes": "A-line silhouette, lace detail on the bodice, 2 m train."},
    {"garment_type": "Business suit",  "fabric": "Wool gabardine", "color": "navy",
     "design_notes": "Two-piece, single-breasted, two-button, tapered trousers."},
    {"garment_type": "Casual shirt",   "fabric": "Cotton poplin",  "color": "white",
     "design_notes": "Slim-fit, French cuffs, hidden placket."},
    {"garment_type": "Summer dress",   "fabric": "Linen",          "color": "beige",
     "design_notes": "Knee-length, sleeveless, side pockets."},
    {"garment_type": "Blazer (alteration)", "fabric": "Wool gabardine", "color": "charcoal",
     "design_notes": "Take in waist 4 cm, shorten sleeves 2 cm."},
    {"garment_type": "Evening gown",   "fabric": "Silk charmeuse", "color": "burgundy",
     "design_notes": "Floor-length, halter neckline, open back."},
]


class Command(BaseCommand):
    help = "Populate the database with realistic demo data."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true",
                            help="Delete existing demo records before seeding.")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            self.stdout.write(self.style.WARNING("Wiping existing data…"))
            for m in (Delivery, StageHistory, TicketMaterial, WorkTicket,
                      Measurement, Garment, Order, Material, Employee,
                      ServiceType, Customer):
                m.objects.all().delete()

        self.stdout.write("Seeding service catalog…")
        services = [
            ServiceType.objects.create(
                name=name,
                default_price=Decimal(str(price)),
                average_minutes=mins,
                requires_measurement=req_meas,
                description=desc,
            )
            for name, price, mins, req_meas, desc in SERVICE_TYPES
        ]

        self.stdout.write("Seeding employees…")
        employees = [
            Employee.objects.create(first_name=f, last_name=l, role=r, email=e)
            for f, l, r, e in EMPLOYEES
        ]

        self.stdout.write("Seeding materials…")
        materials = [
            Material.objects.create(
                name=name, description=desc, color=color,
                stock_quantity=Decimal(str(stock)), unit=unit,
                cost_per_unit=Decimal(price.strip()),
            )
            for name, desc, color, stock, unit, price in MATERIALS
        ]

        self.stdout.write("Seeding customers…")
        customers = [
            Customer.objects.create(
                first_name=f, last_name=l, email=e, phone=p,
                address=addr, notes=note,
            ) for f, l, e, p, addr, note in CUSTOMERS
        ]

        self.stdout.write("Seeding orders, garments and tickets…")
        today = timezone.localdate()
        orders_built = 0
        for i, customer in enumerate(customers):
            # 1-2 orders per customer
            for _ in range(random.randint(1, 2)):
                order_date = today - timedelta(days=random.randint(0, 40))
                due_date   = order_date + timedelta(days=random.randint(7, 28))

                order = Order.objects.create(
                    customer=customer,
                    order_date=order_date,
                    due_date=due_date,
                    is_urgent=random.random() < 0.2,
                    observations=random.choice([
                        "", "Customer requested express turnaround.",
                        "Bring saved fabric swatch on first fitting.",
                        "Discount agreed: 10% (loyal customer).",
                    ]),
                )

                # 1-3 garments per order
                for _ in range(random.randint(1, 3)):
                    preset = random.choice(GARMENT_PRESETS)
                    garment = Garment.objects.create(
                        order=order,
                        quantity=random.choice([1, 1, 1, 2]),
                        unit_price=Decimal(random.choice(
                            ["180.00", "240.00", "320.00", "550.00",
                             "900.00", "1200.00"])),
                        **preset,
                    )

                    Measurement.objects.create(
                        garment=garment,
                        bust=Decimal(str(random.randint(78, 110))),
                        waist=Decimal(str(random.randint(60, 95))),
                        hips=Decimal(str(random.randint(85, 115))),
                        shoulder_width=Decimal(str(random.randint(36, 48))),
                        sleeve_length=Decimal(str(random.randint(55, 68))),
                        body_length=Decimal(str(random.randint(90, 140))),
                        neck=Decimal(str(random.randint(34, 44))),
                        additional_notes=random.choice(
                            ["", "Slight adjustment on left shoulder.",
                             "Customer prefers slightly looser waist."]),
                    )

                    ticket = WorkTicket.objects.create(
                        garment=garment,
                        assigned_to=random.choice(employees),
                        priority=random.choice([Priority.LOW, Priority.MEDIUM,
                                                Priority.MEDIUM, Priority.HIGH,
                                                Priority.RUSH]),
                        deadline=due_date - timedelta(days=2),
                        notes="Demo ticket auto-generated by seed_demo.",
                    )

                    # Walk through some stages — mix of in-progress and ready.
                    walk = random.choice([
                        [ProductionStage.DESIGN_CONFIRMED],
                        [ProductionStage.DESIGN_CONFIRMED, ProductionStage.CUTTING],
                        [ProductionStage.DESIGN_CONFIRMED, ProductionStage.CUTTING,
                         ProductionStage.SEWING],
                        [ProductionStage.DESIGN_CONFIRMED, ProductionStage.CUTTING,
                         ProductionStage.SEWING, ProductionStage.FINISHING,
                         ProductionStage.QUALITY_CHECK],
                        [ProductionStage.DESIGN_CONFIRMED, ProductionStage.CUTTING,
                         ProductionStage.SEWING, ProductionStage.FINISHING,
                         ProductionStage.QUALITY_CHECK, ProductionStage.READY],
                    ])
                    for stage in walk:
                        ticket.advance_stage(stage,
                                              by=random.choice(employees),
                                              notes="Auto-generated stage transition.")

                    # Material usage — 1-3 materials per ticket.
                    used = random.sample(materials, k=random.randint(1, 3))
                    for mat in used:
                        TicketMaterial.objects.create(
                            ticket=ticket, material=mat,
                            quantity_used=Decimal(str(round(random.uniform(0.5, 4.0), 2))),
                            notes="",
                        )

                # Some orders are already delivered.
                if random.random() < 0.25:
                    Delivery.objects.create(
                        order=order,
                        delivery_date=timezone.now() - timedelta(days=random.randint(1, 6)),
                        received_by=customer.full_name,
                        staff=random.choice(employees),
                        method=random.choice([DeliveryMethod.PICKUP,
                                              DeliveryMethod.COURIER]),
                        observations="Demo delivery record.",
                    )

                orders_built += 1

        # ----- Alteration orders (short, fixed-price, 4-stage flow) ---------
        self.stdout.write("Seeding alteration orders…")
        alt_orders = 0
        for customer in random.sample(customers, k=min(5, len(customers))):
            order_date = today - timedelta(days=random.randint(0, 7))
            promised  = timezone.now() + timedelta(days=random.randint(1, 5))
            order = Order.objects.create(
                customer=customer,
                order_date=order_date,
                due_date=promised.date(),
                is_urgent=random.random() < 0.3,
                observations="Alteration drop-off.",
            )
            for _ in range(random.randint(1, 2)):
                svc = random.choice(services[:9])  # skip 'Custom-made intake'
                garment = Garment.objects.create(
                    order=order,
                    service_type=svc,
                    garment_type=svc.name,
                    quantity=1,
                    # unit_price auto-copied from service.default_price
                )
                ticket = WorkTicket.objects.create(
                    garment=garment,
                    assigned_to=random.choice(employees),
                    mode=TicketMode.ALTERATION,
                    priority=random.choice([Priority.LOW, Priority.MEDIUM,
                                             Priority.HIGH]),
                    deadline=promised.date(),
                    promised_at=promised,
                    notes="Demo alteration ticket.",
                )
                # alterations move quickly: most are already in sewing or ready
                walk = random.choice([
                    [ProductionStage.SEWING],
                    [ProductionStage.SEWING, ProductionStage.READY],
                ])
                for stage in walk:
                    ticket.advance_stage(
                        stage,
                        by=random.choice(employees),
                        notes="Alteration progress.",
                    )
            alt_orders += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. {len(customers)} customers · "
            f"{orders_built + alt_orders} orders ({alt_orders} alterations) · "
            f"{Garment.objects.count()} garments · "
            f"{WorkTicket.objects.count()} tickets · "
            f"{ServiceType.objects.count()} services · "
            f"{Delivery.objects.count()} deliveries."
        ))
