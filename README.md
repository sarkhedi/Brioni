# Brioni E-Commerce Project

Brioni is a fully functional, premium e-commerce web application built with Django. It features a complete shopping experience with a focus on high-end aesthetics, including product browsing, user accounts, shopping cart management, order processing, and an integrated blog.

## 🚀 Features

- User Accounts: Secure registration, login, profile management, and dashboards.
- Product Catalog: Category filtering, product details, and search.
- Shopping Cart: Cart management with quantity updates.
- Order Management: Checkout, order tracking, and order history.
- Invoicing: Print-friendly invoices for orders.
- Marketing Integration: Banner system for promotions.
- Coupons & Discounts: Coupon code system.
- Blog: News and fashion updates.
- Responsive UI: Modern and responsive design.

## 🛠️ Technology Stack

- Backend: Django (Python)
- Database: SQLite
- Frontend: HTML, CSS, JavaScript
- Templates: Django Templates

## ⚙️ Installation

```bash
git clone <repository-url>
cd brioni
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver