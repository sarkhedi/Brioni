# Brioni E-Commerce Project

Brioni is a fully functional, premium e-commerce web application built with Django. It features a complete shopping experience with a focus on high-end aesthetics, including product browsing, user accounts, shopping cart management, order processing, and an integrated blog.

## 🚀 Features

- **User Accounts**: Secure registration, login, profile management, and personalized dashboards.
- **Product Catalog**: Advanced browsing with category filtering, detailed product views, and dynamic search.
- **Shopping Cart**: Real-time cart management with quantity updates and subtotal calculations.
- **Order Management**: Comprehensive checkout flow, order history tracking, and status updates.
- **Invoicing**: Professional, print-friendly invoice generation for all orders.
- **Marketing Integration**: Dynamic banner system for site-wide promotions and announcements.
- **Coupons & Discounts**: Smart coupon system for applying discounts and offers.
- **Blog**: Content management system for news, fashion tips, and updates.
- **Responsive & Premium UI**: A fully responsive design featuring modern typography, smooth animations, and a high-end visual aesthetic.

## 🛠️ Technology Stack

- **Backend Framework**: Django (Python)
- **Database**: SQLite (Default)
- **Frontend**: Django Templates, HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with a focus on responsiveness and visual polish.

## 📂 Project Structure

The project is organized into modular apps for scalability:

- `apps/accounts`: User authentication and profile management.
- `apps/products`: Product catalog, details, and inventory.
- `apps/category`: Hierarchical category management and navigation.
- `apps/cart`: Shopping cart session logic and storage.
- `apps/orders`: Order processing, tracking, and invoicing.
- `apps/payments`: Payment gateway integration and transaction handling.
- `apps/coupons`: Discount code application and validation.
- `apps/marketing`: Banner ads and promotional content management.
- `apps/blog`: Blog post management and display.

## ⚙️ Installation & Setup

Follow these steps to set up the project locally:

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd brioni
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Apply database migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser (for Admin panel):**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the development server:**
    ```bash
    python manage.py runserver
    ```

7.  **Access the application:**
    - Website: `http://127.0.0.1:8000/`
    - Admin Panel: `http://127.0.0.1:8000/admin/`

## 📧 Email Configuration

The project is configured to use the Django Console Backend for development. Emails (such as password resets or order confirmations) will be printed to your terminal standard output.

## 🤝 Contributing

1.  Fork the repository.
2.  Create a new branch (`git checkout -b feature/YourFeature`).
3.  Commit your changes (`git commit -m 'Add some feature'`).
4.  Push to the branch (`git push origin feature/YourFeature`).
5.  Open a Pull Request.

---
*Built with ❤️ using Django.*
