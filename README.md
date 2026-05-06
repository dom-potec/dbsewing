# Sewing Shop Management System

A Django-based management system for a custom sewing shop. It covers the full
business cycle: customer registration, order intake, garment specification,
production-ticket tracking, material usage, and delivery.

**Authors:** Dominic Potec, Ali Al-Shaheeb, Ana Pintilie

---

## 1. Tech stack

| Layer        | Technology                                |
|--------------|-------------------------------------------|
| Backend      | Django 5 (Python)                         |
| Database     | MySQL 8 (utf8mb4) — switchable to SQLite  |
| ORM          | Django ORM                                |
| Admin / UI   | Django Admin + **Django Unfold** theme    |
| Config       | python-dotenv (.env file)                 |

---

## 2. Quick start

### 2.1 Clone / unzip the project

```bash
cd sewing_shop
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2.2 Configure the database

```bash
cp .env.example .env
# edit .env: set DB_NAME, DB_USER, DB_PASSWORD…
```

Create the MySQL database once (replace credentials as needed):

```sql
CREATE DATABASE sewing_shop CHARACTER SET utf8mb4;
CREATE USER 'sewing_user'@'localhost' IDENTIFIED BY 'sewing_password';
GRANT ALL PRIVILEGES ON sewing_shop.* TO 'sewing_user'@'localhost';
FLUSH PRIVILEGES;
```

> **Tip — no MySQL handy?** Open `sewing_shop/settings.py`, comment out
> the MySQL `DATABASES` block, and uncomment the SQLite block right below.

### 2.3 Migrate, seed, run

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo            # loads ~12 customers + orders + tickets
python manage.py runserver
```

Open:

* **http://127.0.0.1:8000/admin/** — Django Unfold admin (main UI)
* **http://127.0.0.1:8000/dashboard/** — operations dashboard (KPIs + reports)

---

## 3. Project layout

```
sewing_shop/
├── manage.py
├── requirements.txt
├── README.md
├── .env.example
├── sewing_shop/                    ← Django project (settings, urls)
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── shop/                           ← business app
    ├── admin.py                    ← Unfold admin config
    ├── apps.py
    ├── forms.py
    ├── models.py                   ← all 10 entities
    ├── signals.py                  ← order/ticket automation
    ├── urls.py
    ├── views.py                    ← /dashboard view
    ├── management/commands/
    │   └── seed_demo.py            ← demo data generator
    ├── migrations/0001_initial.py
    └── templates/shop/dashboard.html
```

---

## 4. Modules / features

| Module               | Where                                                |
|----------------------|------------------------------------------------------|
| Customer management  | `shop.models.Customer`, `admin.CustomerAdmin`        |
| Order management     | `Order`, `Garment`, inline editing in `OrderAdmin`   |
| Work-ticket mgmt     | `WorkTicket`, `WorkTicketAdmin` (bulk stage actions) |
| Production tracking  | `StageHistory` audit + `WorkTicket.advance_stage()`  |
| Materials & usage    | `Material`, `TicketMaterial` (M:N through table)     |
| Delivery & completion| `Delivery`, signal `delivery_completed`              |
| Reporting / dashboard| `shop/views.py` + `templates/shop/dashboard.html`    |

### 4.1 Workflows implemented

1. **Customer order creation** — staff registers a customer, creates an order,
   adds garments + measurements, and saves with status *Order received*.
2. **Ticket creation & production follow-up** — saving a `WorkTicket` for any
   garment automatically promotes the order to *In production*. Staff use the
   "Advance to: cutting / sewing / finishing / QC / ready" admin actions; every
   transition is logged in `StageHistory`. Tickets can be flagged on hold or
   re-opened for rework.
3. **Order completion & delivery** — when every ticket on the order reaches
   *Ready for pickup*, the order auto-flips to *Completed*. Recording a
   `Delivery` with a real `delivery_date` flips it to *Delivered* and pushes
   every ticket to the *Delivered* stage.

---

## 5. Database schema

A 10-table relational schema, normalized to 3NF. See:

* `shop/migrations/0001_initial.py` — Django schema
* `sewing_shop_schema.sql` — equivalent MySQL DDL
* `ERD.svg` / `ERD.png` — entity-relationship diagram

Main relationships:

* Customer 1—N Order
* Order 1—N Garment
* Garment 1—1 Measurement
* Garment 1—1 WorkTicket
* WorkTicket 1—N StageHistory
* WorkTicket M—N Material (through `TicketMaterial`)
* Order 1—N Delivery
* Employee 1—N WorkTicket / StageHistory / Delivery (`SET NULL` on delete)

---

## 6. Useful commands

```bash
python manage.py seed_demo --reset    # fresh demo data
python manage.py shell                # interactive ORM
python manage.py dbshell              # MySQL CLI on the project DB
```

---

## 7. License / academic note

Submitted as a course project for the Database course.
