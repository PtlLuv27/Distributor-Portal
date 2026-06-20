# 🏪 Distributor Portal — v2.0

> A full-stack Django web application for managing distributor onboarding, product catalogues, customer purchase requests, and multi-role dashboards — built with HTML · CSS · JavaScript · Django 4.2 · SQLite.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2_LTS-092E20?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Version History](#-version-history)
- [Features](#-features)
- [User Roles](#-user-roles)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Database Schema](#-database-schema)
- [Prerequisites](#-prerequisites)
- [Installation & Setup](#-installation--setup)
- [Environment Variables](#-environment-variables)
- [Running the Project](#-running-the-project)
- [Test Accounts Setup](#-test-accounts-setup)
- [URL Reference](#-url-reference)
- [System Workflows](#-system-workflows)
- [Dashboard Guide](#-dashboard-guide)
- [Security Notes](#-security-notes)
- [Common Errors & Fixes](#-common-errors--fixes)
- [Future Enhancements](#-future-enhancements)

---

## 🌟 Overview

Distributor Portal is an enterprise-grade multi-role web application that models the complete lifecycle of a distributor-based business:

- **Distributors** register with their business details and product catalogue, then manage incoming purchase requests from customers
- **Customers** browse the public product catalogue, create purchase requests, and track their order status
- **Admins** oversee all distributors, customers, products, and have a full audit log of every request event

All data is stored in **SQLite** — Django's default database that requires zero configuration. The entire database is a single `db.sqlite3` file created automatically on first `migrate`.

---

## 📌 Version History

| Version | What Was Added |
|---|---|
| **v1.0** | Distributor registration with KYC documents, dual-role authentication (Distributor + Admin), OTP-based password recovery via email/SMS, distributor profile management |
| **v2.0** | Product listing in registration, public customer homepage, customer registration & login, purchase request system, distributor Request tab with Accept/Deny, customer My Cart, admin request audit logs, updated dashboards for all 3 roles |

---

## ✨ Features

### 👨‍💼 Distributor
- Self-registration with multi-step form including **product catalogue** (name, price, GST%)
- Dynamic add/remove product rows during registration (JavaScript, no page reload)
- Full product **CRUD** — add, edit, delete products after registration
- **Requests tab** — see all incoming purchase requests from customers
- **Accept or Deny** each request via Bootstrap modal with an optional note
- Profile management — edit business details, address, contact info, photo
- KYC document upload (Aadhaar, PAN, Salary Slip)
- Change password, view login history

### 🛍️ Customer
- Public registration at `/customer/register/`
- **Browse products** on the homepage without logging in
- Login required to **submit a purchase request** (quantity + optional note)
- **My Cart** — track all requests with status badges (Pending / Accepted / Denied)
- View distributor's response note per request
- Empty state with Browse Products link when no requests exist yet

### 👑 Admin
- Separate login at `/admin-portal/login/` (not linked in public navbar)
- View and manage all **Distributors** — approve, suspend, deactivate accounts
- View all **Customers** with registration date and request count
- Read-only view of all **Products** across all distributors
- **Request Logs** — full audit trail of every purchase request event (Requested / Accepted / Denied) with filters by event type, distributor, date range
- Django admin panel at `/admin/` for model-level CRUD
- Updated KPI dashboard with totals across all entities

### ⚙️ System Automation
- OTP expiry enforced via 10-minute window in database
- Automated **RequestLog** entry on every status change
- `post_save` signals auto-create profiles on user registration
- Login audit logging for every attempt (success + fail)

---

## 👥 User Roles

| Role | Register At | Login At | Key Permission |
|---|---|---|---|
| **Customer** | `/customer/register/` | `/customer/login/` | Browse products, make requests, view My Cart |
| **Distributor** | `/register/` | `/distributor/login/` | Manage products, handle incoming requests |
| **Admin** | Via Django shell (see setup) | `/admin-portal/login/` | Full oversight, request logs, user management |

---

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|---|---|---|
| Python | 3.11+ | Core language |
| Django | 4.2 LTS | Framework — URLs, Views, Models, Forms, Admin, Auth |
| SQLite | 3.x (built-in) | Database — zero config, single file |
| Django Auth | Built-in | CustomUser with email login, session management |
| Django Messages | Built-in | Bootstrap-mapped alert notifications |
| Django Signals | Built-in | Auto-create profiles on user save |
| Django Forms | Built-in | ModelForms with dual-layer validation |
| Django Mail | Built-in | OTP + confirmation emails via SMTP |
| Pillow | 10.x | Profile photo processing (ImageField) |
| python-decouple | 3.8 | `.env` file secrets management |
| Twilio | 8.x (optional) | SMS OTP delivery |

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| HTML5 | 5 | Semantic structure, native input types |
| CSS3 | 3 | Custom styles, CSS variables, form states |
| Bootstrap | 5.3 (CDN) | Grid, cards, badges, modals, alerts, navbar |
| JavaScript | ES6+ (Vanilla) | Form validation, dynamic product rows, request modal |
| Chart.js | 4.x (CDN) | Admin dashboard charts (optional) |
| Google Fonts | CDN | Inter font family |

---

## 📁 Project Structure

```
distributor_portal/
│
├── manage.py
├── db.sqlite3                          ← auto-created; in .gitignore
├── .env                                ← your secrets; in .gitignore
├── .env.example                        ← template; committed to Git
├── .gitignore
├── requirements.txt
├── README.md
│
├── distributor_portal/                 ← Django project config
│   ├── settings.py
│   ├── urls.py                         ← root URL dispatcher
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/                           ← Auth app (v1.0)
│   ├── models.py                       ← CustomUser, OTPVerification, LoginActivity
│   ├── managers.py                     ← CustomUserManager
│   ├── backends.py                     ← EmailBackend (login with email)
│   ├── forms.py                        ← LoginForm, ForgotPasswordForm, OTPVerifyForm
│   ├── views.py                        ← login, logout, OTP, admin dashboard views
│   ├── utils.py                        ← generate_otp(), send_otp_email(), send_otp_sms()
│   ├── urls.py
│   └── admin.py
│
├── distributors/                       ← Distributor app (v1.0 + v2.0)
│   ├── models.py                       ← DistributorProfile, Product
│   ├── forms.py                        ← RegistrationForm, ProfileUpdateForm, ProductForm
│   ├── views.py                        ← register, dashboard, profile, product CRUD, requests
│   ├── validators.py                   ← gst_validator, phone_validator
│   ├── urls.py
│   └── admin.py
│
├── customers/                          ← Customer app (NEW in v2.0)
│   ├── models.py                       ← CustomerProfile, PurchaseRequest, RequestLog
│   ├── forms.py                        ← CustomerRegistrationForm, PurchaseRequestForm
│   ├── views.py                        ← homepage, register, login, my_cart, request_create
│   ├── urls.py
│   └── admin.py
│
├── templates/
│   ├── base.html                       ← navbar, messages block, Bootstrap CDN
│   ├── accounts/
│   │   ├── distributor_login.html
│   │   ├── admin_login.html
│   │   ├── forgot_password.html
│   │   ├── verify_otp.html
│   │   └── reset_password.html
│   ├── distributors/
│   │   ├── register.html               ← includes product rows section
│   │   ├── dashboard.html
│   │   ├── profile_edit.html
│   │   ├── product_list.html           ← NEW v2.0
│   │   ├── product_form.html           ← NEW v2.0
│   │   └── request_list.html           ← NEW v2.0
│   ├── customers/
│   │   ├── homepage.html               ← NEW v2.0 — public product catalogue
│   │   ├── customer_register.html      ← NEW v2.0
│   │   ├── customer_login.html         ← NEW v2.0
│   │   ├── my_cart.html               ← NEW v2.0
│   │   └── request_form.html           ← NEW v2.0
│   └── admin/
│       ├── dashboard.html
│       ├── distributor_list.html
│       ├── customer_list.html          ← NEW v2.0
│       ├── product_list.html           ← NEW v2.0
│       └── request_logs.html           ← NEW v2.0
│
├── static/
│   ├── css/
│   │   └── main.css
│   └── js/
│       ├── form_validation.js          ← registration form client-side validation
│       ├── password_strength.js        ← password strength meter
│       ├── product_form.js             ← NEW v2.0 — dynamic product add/remove
│       └── request_modal.js            ← NEW v2.0 — Accept/Deny modal
│
└── media/
    └── profiles/                       ← uploaded profile photos; in .gitignore
```

---

## 🗄️ Database Schema

### Entity Relationships

```
CustomUser (1) ──── (1) DistributorProfile ──── (N) Product
                                                      |
CustomUser (1) ──── (1) CustomerProfile               |
                         |                            |
                         └──── (N) PurchaseRequest ───┘
                                      |
                                      └──── (N) RequestLog ──── CustomUser (actor)

CustomUser (1) ──── (N) OTPVerification
CustomUser (1) ──── (N) LoginActivity
```

### Table Summary

| Table | App | Key Fields |
|---|---|---|
| `accounts_customuser` | accounts | email (login), full_name, phone, role, is_active |
| `accounts_otpverification` | accounts | otp_code (hashed), expires_at, is_used, attempts |
| `accounts_loginactivity` | accounts | login_time, ip_address, status (SUCCESS/FAILED) |
| `distributors_distributorprofile` | distributors | business_name, business_type, gst_number, is_approved |
| `distributors_product` | distributors | name, price, gst_percent, is_active, distributor_id |
| `customers_customerprofile` | customers | user_id, created_at |
| `customers_purchaserequest` | customers | customer, product, quantity, status, notes, responded_at |
| `customers_requestlog` | customers | event, actor, note, created_at, purchase_request_id |

### Purchase Request Status Flow

```
[PENDING] ──── Distributor Accepts ──── [ACCEPTED]
    │
    └────── Distributor Denies ──────── [DENIED]
```

---

## 📦 Prerequisites

| Tool | Minimum Version | Check |
|---|---|---|
| Python | 3.11+ | `python --version` |
| pip | 23+ | `pip --version` |
| Git | Any | `git --version` |

> SQLite comes **built into Python** — no separate installation needed.

---

## 🚀 Installation & Setup

### Step 1 — Clone the Repository

```bash
git clone https://github.com/yourusername/distributor_portal.git
cd distributor_portal
```

### Step 2 — Create & Activate Virtual Environment

```bash
python -m venv venv
```

```bash
# Mac / Linux
source venv/bin/activate

# Windows (Command Prompt)
venv\Scripts\activate.bat

# Windows (PowerShell)
venv\Scripts\Activate.ps1
```

You should see `(venv)` at the start of your terminal prompt.

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Set Up Environment Variables

```bash
# Mac / Linux
cp .env.example .env

# Windows
copy .env.example .env
```

Open `.env` and fill in your values (see Environment Variables section below).

### Step 5 — Run Migrations

```bash
python manage.py makemigrations accounts
python manage.py makemigrations distributors
python manage.py makemigrations customers
python manage.py migrate
```

After success you should see:
```
Applying accounts.0001_initial... OK
Applying distributors.0001_initial... OK
Applying customers.0001_initial... OK
```

A `db.sqlite3` file will appear in your project root automatically.

### Step 6 — Create Superuser

```bash
python manage.py createsuperuser
```

Enter your email and password when prompted.

### Step 7 — Make the Superuser an Admin

```bash
python manage.py shell
```

Paste this and press Enter:

```python
from accounts.models import CustomUser
u = CustomUser.objects.get(email='your@email.com')
u.role = 'ADMIN'
u.is_staff = True
u.save()
exit()
```

### Step 8 — Run the Server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** 🎉

---

## 🔐 Environment Variables

```env
# ── Django ────────────────────────────────────────────────────
# Generate one at: https://djecrety.ir
SECRET_KEY=your-very-long-random-secret-key-here

# ── Email (Gmail SMTP) ───────────────────────────────────────
EMAIL_HOST_USER=yourgmail@gmail.com
EMAIL_HOST_PASSWORD=abcd efgh ijkl mnop

# ── Twilio SMS (optional — leave blank to use email OTP only) ─
TWILIO_ENABLED=False
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
```

### Getting a Gmail App Password

1. Go to [myaccount.google.com](https://myaccount.google.com)
2. **Security** → **2-Step Verification** (must be enabled first)
3. Scroll down → **App Passwords**
4. Type any name (e.g. `distributor_portal`) → click **Create**
5. Copy the 16-character code → paste into `EMAIL_HOST_PASSWORD`

> ⚠️ You only see the App Password **once**. If you lose it, delete it and create a new one.

---

## ▶️ Running the Project

```bash
# Ensure virtual environment is active — you should see (venv)
python manage.py runserver

# Run on a different port if 8000 is busy
python manage.py runserver 8080
```

---

## 🧪 Test Accounts Setup

You need **3 separate accounts** to test every feature.

| Account | How to Create |
|---|---|
| **Customer** | Visit `/customer/register/` and register normally |
| **Distributor** | Visit `/register/` — add at least 1 product during registration |
| **Admin** | Created via `createsuperuser` + Django shell role update (Step 7) |

### Full End-to-End Test Flow

```
STEP 1 — As Customer (no login)
  Visit /  →  Browse products  →  Click Buy
  Confirm: redirected to /customer/login/?next=...

STEP 2 — As Customer (logged in)
  Login  →  Redirected back to request form
  Submit quantity + note
  Check /customer/cart/ — status = PENDING

STEP 3 — As Distributor
  Login  →  Requests tab  →  See PENDING request
  Click Accept  →  Add note  →  Confirm
  Status changes to ACCEPTED

STEP 4 — Back as Customer
  Refresh /customer/cart/
  Status = ACCEPTED, distributor note visible

STEP 5 — As Admin
  Login at /admin-portal/login/
  Request Logs tab → REQUESTED + ACCEPTED events both logged
  Actor, note, product, timestamp all visible
```

---

## 🗺️ URL Reference

### Public URLs (no login required)

| URL | Description |
|---|---|
| `/` | Homepage — public product catalogue |
| `/customer/register/` | Customer self-registration |
| `/customer/login/` | Customer login |
| `/register/` | Distributor self-registration |
| `/distributor/login/` | Distributor login |
| `/forgot-password/` | Enter email to receive OTP |
| `/verify-otp/` | Enter received OTP |
| `/reset-password/` | Set new password after OTP |

### Customer URLs (login required)

| URL | Description |
|---|---|
| `/customer/cart/` | My Cart — all purchase requests with status |
| `/request/create/<product_id>/` | Submit a purchase request |
| `/request/cancel/<id>/` | Cancel a PENDING request |
| `/customer/profile/` | View and edit profile |

### Distributor URLs (login required)

| URL | Description |
|---|---|
| `/distributor/dashboard/` | Main dashboard |
| `/distributor/profile/edit/` | Edit profile |
| `/distributor/products/` | List and manage products |
| `/distributor/products/add/` | Add new product |
| `/distributor/products/edit/<id>/` | Edit product |
| `/distributor/products/delete/<id>/` | Delete product |
| `/distributor/requests/` | Incoming purchase requests |
| `/distributor/requests/<id>/accept/` | Accept a request |
| `/distributor/requests/<id>/deny/` | Deny a request |
| `/logout/` | Logout |

### Admin URLs (Admin role required)

| URL | Description |
|---|---|
| `/admin-portal/login/` | Admin login (not in public navbar) |
| `/admin-portal/dashboard/` | Overview with KPI cards |
| `/admin-portal/distributors/` | Manage all distributors |
| `/admin-portal/customers/` | View all customers |
| `/admin-portal/products/` | View all products (read-only) |
| `/admin-portal/request-logs/` | Full request audit log |
| `/admin/` | Django admin panel |

---

## 🔄 System Workflows

### Distributor Registration

```
Visit /register/
  → Fill personal + business details
  → Add products (min 1) with JS dynamic rows
  → JS validates on submit (client-side, instant)
  → Django validates on POST (server-side, cannot bypass)
  → CustomUser + DistributorProfile + Products saved
  → Confirmation email sent
  → Green alert shown → redirect to /distributor/login/
```

### Purchase Request Lifecycle

```
Customer clicks Buy (no login) → redirect to login → back to request form
Customer submits quantity + note
  → PurchaseRequest created (PENDING)
  → RequestLog created (REQUESTED)
  → Redirect to /customer/cart/

Distributor sees request → clicks Accept/Deny → modal with note
  → PurchaseRequest updated (ACCEPTED or DENIED)
  → RequestLog created (ACCEPTED or DENIED)

Customer refreshes cart → sees new status + note
Admin sees all events in Request Logs tab
```

### OTP Password Recovery

```
Forgot Password → enter email
  → 6-digit OTP generated → SHA-256 hashed → saved to DB
  → Raw OTP emailed to user (expires in 10 minutes)
  → Enter OTP (max 3 attempts, then 15-min lockout)
  → Set new password → login
```

---

## 📊 Dashboard Guide

### Distributor Dashboard Tabs

| Tab | Contents |
|---|---|
| **Overview** | KPI cards: Total Products, Pending Requests, Accepted, Denied |
| **Profile** | View and edit business and personal details |
| **Products** | Add / Edit / Delete own products |
| **Requests** | Incoming requests — Accept/Deny with note modal |
| **Documents** | Uploaded KYC docs with verification status |
| **Security** | Login history, change password |

### Customer Dashboard

| Section | Contents | Login Required? |
|---|---|---|
| **Homepage (/)** | Product cards from all approved distributors | No |
| **My Cart** | All purchase requests with status + notes | Yes |
| **Profile** | Edit name, phone | Yes |
| **Change Password** | Update password | Yes |

### Admin Dashboard Tabs

| Tab | Contents |
|---|---|
| **Overview** | KPIs: Total Distributors, Customers, Products, Pending Requests |
| **Distributors** | Approve, suspend, view all distributors |
| **Customers** | All customers with request counts |
| **Products** | All products across all distributors (read-only) |
| **Request Logs** | Full audit trail with event, actor, note, timestamp — filterable |
| **Login Activity** | All login attempts with IP and status |

---

## 🔒 Security Notes

### Files That Must Never Be Committed

```
.env          ← SECRET_KEY, Gmail password, Twilio keys
db.sqlite3    ← All user data including hashed passwords
media/        ← KYC documents — Aadhaar and PAN cards (PII)
```

The `.gitignore` already excludes these. Verify with `git status` before every push.

### Security Features

| Feature | Implementation |
|---|---|
| Password hashing | Django PBKDF2 + SHA256 |
| OTP hashing | SHA-256 — raw OTP never stored |
| OTP expiry | 10-minute `expires_at` field |
| OTP reuse prevention | `is_used=True` after verification |
| Brute force protection | 3 wrong attempts → 15-min lockout |
| Role enforcement | `user.role` checked in every view |
| CSRF protection | `{% csrf_token %}` in every form |
| Session expiry | 30-minute idle timeout |
| Login audit | Every attempt logged to `LoginActivity` |
| Admin URL hidden | Not in public navbar |
| Secrets management | `python-decouple` reads `.env` |

---

## 🐛 Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `no such table: accounts_customuser` | Migrations not created | Run `makemigrations accounts distributors customers` then `migrate` |
| `ModuleNotFoundError: No module named 'decouple'` | Not installed | `pip install python-decouple` |
| `ModuleNotFoundError: No module named 'PIL'` | Pillow not installed | `pip install Pillow` |
| `SMTPAuthenticationError` | Wrong email password | Use Gmail **App Password**, not regular password |
| `(venv)` not showing | venv not active | Re-run the activate command for your OS |
| Port 8000 already in use | Another process | `python manage.py runserver 8080` |
| `AUTH_USER_MODEL` error | Custom model set after first migrate | Delete `db.sqlite3`, re-run all makemigrations + migrate |
| Products not on homepage | Distributor not approved | Admin → Distributors tab → Approve |
| Buy button redirects to login | Customer not logged in | Expected behaviour — login and try again |
| OTP not received | SMTP misconfigured | Check `.env` email values and Gmail App Password |

---

## 🚀 Future Enhancements

| Feature | Technology | Priority |
|---|---|---|
| Email verification on registration | Django + token | High |
| Order confirmation email on Accept | Django Mail | High |
| Migrate to PostgreSQL | psycopg2 | High (production) |
| REST API for mobile app | Django REST Framework + JWT | Medium |
| Real-time request notifications | Django Channels (WebSocket) | Medium |
| Product image upload | Pillow + ImageField | Medium |
| Pagination on all list views | Django Paginator | Medium |
| CSV export for admin logs | Python csv module | Medium |
| Razorpay payment gateway | Razorpay SDK | Medium |
| Two-factor authentication | django-otp | High (security) |
| Rate limiting on login | django-ratelimit | High (security) |
| Docker containerisation | Docker + Compose | Low |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit with Conventional Commits: `feat: add product image upload`
4. Push: `git push origin feature/your-feature-name`
5. Open a Pull Request
