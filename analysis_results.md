# Django Project Overview: fiiniixtech_site

This Django project (`fiiniixtech_site`) is a web platform that integrates an e-commerce shop, payment processing, real-time client-support chat, and two IoT telemetry tracking systems (Solar and Substation Power). 

---

## 🛠️ Main Tech Stack & Dependencies

- **Web Framework**: Django 3.2.8
- **Real-time Communications**: Django Channels (utilizing Redis channels)
- **Database**: SQLite3 (`db.sqlite3` is locally present; options for MySQL also exist)
- **Assets**: Whitenoise (for serving static assets), Bootstrap 5, jQuery, Slick (for carousel slides)
- **Payments Integrations**: Paystack & Flutterwave
- **External Packages**:
  - `django-countries`
  - `django-phonenumber-field`
  - `django-crispy-forms` & `crispy-bootstrap5`
  - `rest_framework` (Django REST Framework)
  - `whitenoise`

---

## 📂 Project Structure & Architecture

### Directory Tree Layout

```
fiiniix/                    # Project Root
├── fiiniixtech/            # Main configuration settings, ASGI/WSGI configs & core URLs
├── authentication/         # Custom User/Staff models, registration, login & OTP logic
├── shop/                   # E-commerce store (Products, Categories, and Brands)
├── basket/                 # Cart logic storing selections via DB and session keys
├── payment/                # Checkout pipeline integrating Paystack/Flutterwave, order logs, logistics tracking
├── iotSolar_proj/          # IoT solar panel logging system and graphs dashboard
├── iotPowerSystem/         # IoT three-phase power substation logger and live status metrics
├── chat/                   # Async customer support chat room (Django Channels WebSockets)
├── mainpage/               # Public-facing home landing pages, contact form, and service profiles
├── staffpage/              # Backoffice administration panel for payment, logistics and user curation
├── templates/              # Base and component-level HTML files for all frontend pages
├── static/                 # Static assets (stylesheets, JavaScript files, images, vector icons)
└── db.sqlite3              # Active local SQLite database
```

### Architectural Relations Map

```mermaid
graph TD
    classDef config fill:#85C1E9,stroke:#333,stroke-width:2px;
    classDef auth fill:#F9E79F,stroke:#333,stroke-width:2px;
    classDef ecom fill:#F1948A,stroke:#333,stroke-width:2px;
    classDef iot fill:#A9DFBF,stroke:#333,stroke-width:2px;
    classDef panel fill:#D7BDE2,stroke:#333,stroke-width:2px;

    fiiniixtech[fiiniixtech <br/> Configuration]:::config
    authentication[authentication <br/> Custom Users/OTP]:::auth
    
    shop[shop <br/> Product Catalog]:::ecom
    basket[basket <br/> Carts & Sessions]:::ecom
    payment[payment <br/> Gateways/Logistics]:::ecom
    
    chat[chat <br/> WebSockets Support]:::auth
    
    iotSolar_proj[iotSolar_proj <br/> Solar Telemetry]:::iot
    iotPowerSystem[iotPowerSystem <br/> Substation Logging]:::iot
    
    mainpage[mainpage <br/> Public Site]:::panel
    staffpage[staffpage <br/> Admin Panel]:::panel

    fiiniixtech --> authentication
    fiiniixtech --> shop
    fiiniixtech --> payment
    fiiniixtech --> basket
    fiiniixtech --> chat
    fiiniixtech --> iotSolar_proj
    fiiniixtech --> iotPowerSystem
    fiiniixtech --> mainpage
    fiiniixtech --> staffpage

    payment -.-> basket
    payment -.-> shop
    staffpage -.-> payment
    staffpage -.-> authentication
```

---

## 🧩 App Components Breakdowns

### 1. Main Configuration: [fiiniixtech](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/fiiniixtech)
- **[settings.py](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/fiiniixtech/settings.py)**: Configures Django Channels (`ASGI_APPLICATION = 'fiiniixtech.asgi.application'`), standard databases (SQLite3/MySQL), custom user model (`authentication.User`), context processors for navigation data (basket details, categories), and payment keys.
- **[urls.py](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/fiiniixtech/urls.py)**: Routes URLs across all apps. Enforces admin-only access to Django Admin for superusers.

---

### 2. User & Auth: [authentication](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/authentication)
- **[models.py](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/authentication/models.py)**: 
  - **`User`**: Custom user subclassing `AbstractBaseUser` with customer tiers (L1–L4), phone verification, profile pictures, and OTP storage fields.
  - **`Staff`**: Separate custom user model for staff and admin roles to keep internal and external users separate.
  - **`Notification`**: Direct model-backed notifications system for specific users.

---

### 3. E-commerce Pipeline
- **[shop](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/shop)**:
  - Tracks **`Product`**, **`Category`**, and **`ProductOwnCompany`** (who makes/sells it). Features multiple image assets, purchase vs selling pricing, and stocking statuses.
- **[basket](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/basket)**:
  - Tracks session-based and database-backed shopping cart items (`Basket` and `BasketItem`).
- **[payment](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/payment)**:
  - Connects to Paystack and Flutterwave.
  - **`Payments`**: Logs payments, customer references, transactional status, and detailed logistics dispatch timelines (`dispatched_at`, `delivered_at`, courier information, tracking number/URL).

---

### 4. IoT Telemetry Components
- **[iotSolar_proj](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/iotSolar_proj)**:
  - Tracks **`DataSolar`** containing voltage, currents, power, temperature, and sun intensity.
  - Generates JSON endpoints for real-time charting (voltage chart, current chart, power chart, temp chart).
- **[iotPowerSystem](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/iotPowerSystem)**:
  - Manages substation power grids. Tracks **`Station`** profiles (geolocation, ZIP, maximum power limits) and logging objects (**`Data`**) measuring three-phase electrical metrics (`voltage_r`, `voltage_y`, `voltage_b`, etc.) along with temperature metrics.

---

### 5. Collaboration: [chat](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/chat)
- Integrates Django Channels and WebSockets.
- **`Conversation`**: Links customers to support staff.
- **`ChatMessage`**: Logs support conversations with message read flags (`is_read_by_customer`, `is_read_by_staff`).
- **`consumers.py`**: Hosts `ChatConsumer` and `NotificationConsumer` for instantaneous, asynchronous notifications and chat room updates.

---

### 6. Public Pages & Support Dashboards
- **[mainpage](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/mainpage)**:
  - Houses the landing page slideshow displays, contact forms, service lists, policies, and terms of service.
- **[staffpage](file:///c:/GBEMILEKE/PROJECT/fiiniix_vps_github/fiiniix/staffpage)**:
  - A secure back-office admin system. Staff can register new staff members, review transaction histories, update shipping/logistics tracking numbers, and view sales statistics.

---

## 📈 Database Summary & State

The project uses `db.sqlite3` locally, and holds migration histories for all apps.
- Inactive folders: `dtms` contains code that seems to have been replaced by/migrated into `iotPowerSystem`, as it is not listed in `settings.py` or configured under any URL pattern.

---
