# Secure E-Post Office Management System

A modern, secure, and user-friendly web application for managing postal services, built with Django.

---

## 🚀 Project Overview
This project digitizes the post office experience, allowing users to:
- Register and manage their profile
- Browse and calculate prices for postal services
- Create and track shipments with real-time updates
- Staff/admins can manage shipments and update statuses
- All critical actions are audit-logged for security

---

## ✅ Features Completed

### 1. User & Authentication
- User registration, login, logout, and profile management
- Profile photo upload and address/phone fields
- Password reset (UI; email backend setup needed)

### 2. Services
- Dynamic service catalog (Speed Post, Registered Mail, etc.)
- Modern, responsive services list and detail pages
- Price calculator with destination and weight logic

### 3. Tracking
- Create shipment (with product list, quantity, and weight)
- Generates unique tracking number
- Track package with visual timeline and progress bar
- Shipment history dashboard for users
- Staff/admin can update shipment status via Django Admin

### 4. Admin & Staff Tools
- Enhanced Django Admin for Services, Shipments, Tracking Events, and User Profiles
- Bulk status update actions for shipments
- Inline tracking event history in admin

### 5. Security & Audit
- Audit logging for logins, logouts, shipment creation/updates
- Read-only audit log viewer in admin

---

## ⏳ Features In Progress / To Do

- **Audit Logging Expansion:**
  - Log more actions (profile updates, failed logins, etc.)
- **Staff Dashboard:**
  - Connect the staff dashboard UI to backend logic for real-time shipment management
- **Payment Integration (Mock):**
  - Add a payment step before confirming shipment
- **Email Notifications:**
  - Send emails on registration, shipment creation, and delivery
- **User-Facing Tracking Enhancements:**
  - Add PDF/printable shipping label with barcode/QR
  - Allow users to edit/cancel pending shipments
- **Business/Analytics Dashboard:**
  - Show revenue, shipment stats, and trends for staff

---

## 🛠️ How to Run
1. Clone the repo
2. Install dependencies (`pip install -r requirements.txt`)
3. Run migrations (`python manage.py migrate`)
4. Create a superuser (`python manage.py createsuperuser`)
5. Start the server (`python manage.py runserver`)
6. Access at [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 📚 Tech Stack
- Django 4.x
- Bootstrap 5
- SQLite (default, easy to switch to Postgres)

---

## 🙏 Credits
Developed by Anil Chowdary

---

## 📈 Progress
- All core user and staff features are functional
- UI is modern and mobile-friendly
- Security and audit logging are in place
- Ready for demo and further enhancements!
