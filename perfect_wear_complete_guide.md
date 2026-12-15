# The Perfect Wear: Complete Project Guide

An online garment shopping website, based on the manual system of Yug Fashion.
Built with Python, Django, PostgreSQL and Bootstrap, developed step by step in Google Antigravity.

---

## 1. Technology Stack

| Layer | Technology | Notes |
|---|---|---|
| Language | Python | Main backend language |
| Backend framework | Django | Models, views, templates, authentication |
| Database | PostgreSQL | Port 5432 (default); replaces MySQL from the project document |
| Front-end markup | HTML | Page structure |
| Front-end styling | CSS | Custom styles on top of Bootstrap |
| Front-end scripting | JavaScript | Browser interactivity |
| UI framework | Bootstrap 5 | Responsive, dark theme |
| IDE | Antigravity | AI coding IDE |
| Version control | Git | Track code changes |
| Database viewer | pgAdmin | View and check tables |

**Password safety:** keep the database password only in the `.env` file. Never type it into a prompt or paste it into a chat. Port 5432 is PostgreSQL's default.

---

## 2. Project Understanding

### Modules (user roles)

| Module | What they do |
|---|---|
| **Admin** | Manages customers, suppliers, delivery persons, categories, sub-categories, products, purchases, purchase returns, orders, cancel/return orders, payments, offers, notifications, reports, feedback. Assigns orders to delivery persons. |
| **Customer** | Login, profile, browse and search, offers, wishlist, cart, place order, pay, cancel/return, notifications, feedback and ratings. |
| **Visitor** | Registration, view categories, products, offers and ratings (cannot buy). |
| **Delivery Person** | Login, profile, view and take assigned orders, update delivery status. |

### Key features
Customer registration, secure login, role-based access, product catalogue with brand and features, category and sub-category browsing, product search, wishlist, cart, discounts and offers, order placement, cash on delivery and online payment, cancel and return order, invoice generation, feedback and ratings, supplier management, purchase and purchase return, automatic stock update, delivery assignment and status update, notifications, customer management, admin reports, responsive interface.

### Database tables (from the data dictionary)

| Group | Tables |
|---|---|
| Location and company | State, City, Area, Company, Role |
| Users | User, Delivery_Person, Delivery_Person_Details |
| Catalogue | Category, Sub_Category, Product, Brand, Feature, Product_Has_Feature, Image |
| Offers | Offers, Product_Has_Offers |
| Purchasing | Supplier, Purchase, Purchase_Details, Purchase_Return, Purchase_Return_Details |
| Sales | Order, Order_Details, Order_Return, Order_Return_Details, Payment_Type |
| Customer activity | Cart, Wishlist, Feedback_Rating |
| Added by us | Notification |

### System flow
Open website, then register or login, then authenticate, then go to the role dashboard (Customer, Admin, Visitor or Delivery Person), then reports and notifications, then logout.
The project document also has DFD Level 0 (context), Level 1 and Level 2 for each module, and an ER diagram of the main entities: User, Category, Sub_Category, Product, Offer, Cart, Order, Order_Details and Feedback_Rating.

### Feasibility (summary)
Technical: free, well-supported tools. Economic: low cost, saves paperwork. Operational: simple interface for all roles. Schedule: requirement analysis, design, database design, frontend, backend, integration, testing, documentation.

---

## 3. Problems in the Document (fixed while building)

| # | Problem | Fix |
|---|---|---|
| 1 | Order table typos: `Oreder_Status`, `SGDT`; `Cancel_Date` is a Varchar | Rename to `Order_Status` and `SGST`; use a nullable DateField |
| 2 | Image table has no image file or URL field | Add an ImageField |
| 3 | Phone and GST numbers are `Int(10)` | Use text (CharField) |
| 4 | Purchase table has no `Purchase_Id` primary key | Add `Purchase_Id` |
| 5 | Order_Details marks `Order_Id` only as a foreign key | Make it part of the composite key |
| 6 | Passwords are plain Varchar(45) | Use Django's password hashing |
| 7 | Notifications are a feature but have no table | Add a Notification model |

---

## 4. How to Use the 10 Prompts

1. Create your project folder and open it in Antigravity.
2. Open the Agent panel and paste **one prompt at a time**.
3. Let the agent finish, run what it tells you, and check the line under each step.
4. If something fails, paste the full error text back to the agent and ask it to fix it and explain why.
5. Keep `PROJECT_CONTEXT.md` in the folder: every later prompt reads it.
6. If a step feels too big, tell the agent to do it in small parts and let you test after each part.

These prompts assume Windows. Get Antigravity from Google's official download page.

---

## 5. The 10 Prompts

### Step 1: Installation and PROJECT_CONTEXT
Install the tools and give the agent the full project memory.

```text
I am a complete beginner. Help me set up my Windows PC for a Django project called "The Perfect Wear" (online garment shop). Guide me step by step and verify each tool with a command:
1. Install Python 3.12+ (tick "Add to PATH"), Git, and PostgreSQL 16+ with pgAdmin (keep the default port 5432 and ask me to choose the postgres password).
2. Verify with: python --version, pip --version, git --version, psql --version.
3. Create the folder "perfect_wear" and inside it a file PROJECT_CONTEXT.md containing:
- Project: The Perfect Wear, online garment shopping website, based on the manual system of Yug Fashion.
- Stack: Python, Django, PostgreSQL (port 5432), HTML, CSS, JavaScript, Bootstrap 5. Dark, clean, responsive UI.
- Roles: Admin, Customer, Visitor (not logged in: register, browse categories/products, offers, ratings), Delivery Person.
- Customer: login, profile, browse, search, offers, wishlist, cart, checkout, payment (COD or online), cancel order, return order, notifications, feedback and rating.
- Admin: manage customers, suppliers, delivery persons, categories, sub-categories, brands, features, products, purchases, purchase returns, orders, cancel/return orders, payments, offers, notifications, reports, feedback; assign orders to delivery persons.
- Delivery Person: login, profile, view and take assigned orders, update delivery status.
- Tables: State, City, Area, Company, Role, User, Category, Sub_Category, Feature, Product_Has_Feature, Brand, Offers, Product, Product_Has_Offers, Image, Supplier, Purchase, Purchase_Details, Purchase_Return, Purchase_Return_Details, Payment_Type, Order, Order_Details, Order_Return, Order_Return_Details, Wishlist, Cart, Feedback_Rating, Delivery_Person, Delivery_Person_Details, Notification.
- Rules: hash passwords, CSRF protection, role-based access, stock updates automatically on purchase, order and returns, database password only in .env. Explain every step simply and add comments in code.
Tell me when done and what to do next.
```

**Check:** all four version commands work and `PROJECT_CONTEXT.md` exists.

### Step 2: Django setup and PostgreSQL connection
Create the project skeleton and connect it to the database.

```text
Read PROJECT_CONTEXT.md. Set up the Django project:
1. Create and activate a virtual environment and a requirements.txt (Django, psycopg2-binary, Pillow, python-dotenv).
2. Create project "config" in the current folder and apps: accounts, catalog, purchase, sales, delivery, reports.
3. Create PostgreSQL database perfect_wear_db (UTF8). Configure settings.py with the engine django.db.backends.postgresql, host localhost and port 5432, reading name, user and password from a .env file (never hard-code them). Add .gitignore that hides .env.
4. Configure static and media folders and a templates folder, and register all apps.
5. Run migrate, create a superuser, start the server, and tell me the URL to test.
If the database connection fails, explain the likely causes (wrong password, service not running, wrong port) and how to fix them. Explain each command in one line.
```

**Check:** the Django welcome page opens at `127.0.0.1:8000`.

### Step 3: Database models
Turn the data dictionary into Django models.

```text
Read PROJECT_CONTEXT.md. Create Django models for ALL listed tables, spread across apps (location, Role, Company and User in accounts; Category, Sub_Category, Brand, Feature, Product, Image, Offers in catalog; Supplier, Purchase and returns in purchase; Order, Cart, Wishlist, Feedback, Payment_Type, Notification in sales; Delivery_Person in delivery).
Use proper foreign keys and these fixes over my document:
- Phone and GST fields as CharField. Add Purchase_Id as primary key. Name it SGST. Order_Status as a choices field (Pending, Confirmed, Shipped, Delivered, Cancelled). Cancel_Date as a nullable DateField.
- Image model uses an ImageField.
- Composite-key tables (Product_Has_Feature, Product_Has_Offers, Cart, Wishlist, Feedback_Rating) use unique_together.
- Use a custom User model (AbstractUser) with Role and Area foreign keys.
Register everything in admin.py, run makemigrations and migrate, and show me how to see the tables in pgAdmin. Explain how each model maps to the data dictionary.
```

**Check:** all tables appear in pgAdmin and in Django admin.

### Step 4: Authentication and roles
Register, login, logout, and send each role to its own dashboard.

```text
Read PROJECT_CONTEXT.md. Build authentication in the accounts app:
1. Customer registration (visitor becomes customer) with validation, hashed password and State/City/Area dropdowns.
2. One login page for Admin, Customer and Delivery Person that redirects by role, with an error message for invalid login.
3. Logout, profile view/edit, change password.
4. Decorators admin_required, customer_required, delivery_required so a role cannot open another role's pages.
5. A management command that seeds the Role table.
Add simple placeholder dashboards per role to prove redirection works, and show me how to test all cases.
```

**Check:** each role lands on its own dashboard and cannot open the others.

### Step 5: Base layout, Visitor and public pages
Dark Bootstrap theme plus everything a visitor can see.

```text
Read PROJECT_CONTEXT.md. Create a base template with a dark Bootstrap 5 theme, a navbar that changes by role (Visitor, Customer, Admin, Delivery), a footer, and Django messages. Then build the Visitor module: home page with featured products and offers, category and sub-category browsing, product list with search and filters (category, brand, price), product detail page (images, features, brand, discount price, ratings and feedback), offers page, and registration link. Add a few sample categories and products through a seed command so pages are not empty.
```

**Check:** a visitor can browse and search without logging in.

### Step 6: Admin module, master data
CRUD screens for everything the shop sells.

```text
Read PROJECT_CONTEXT.md. In the Admin dashboard (custom pages, not Django admin) build list, add, edit and delete screens with search and pagination for: Customers, Suppliers, Delivery Persons, Categories, Sub-Categories, Brands, Features, Products (with multiple images and features), Offers (apply offers to products). Include a dashboard with counts (customers, products, orders, low stock). Add confirmation before delete and validation on every form.
```

**Check:** admin can add a product with images, features and an offer.

### Step 7: Purchase and stock management
Buying from suppliers and automatic stock update.

```text
Read PROJECT_CONTEXT.md. Build the purchase module for Admin: create a Purchase for a Supplier with many Purchase_Details lines, calculate total and GST, mark status, and automatically INCREASE product stock when received. Build Purchase Return with Purchase_Return_Details and reason, which automatically DECREASES stock. Use database transactions so stock never becomes wrong or negative. Add list and detail pages, and a printable purchase view.
```

**Check:** stock changes correctly after a purchase and a return.

### Step 8: Customer shopping flow
Wishlist, cart, checkout, payment, cancel, return, feedback.

```text
Read PROJECT_CONTEXT.md. Build the Customer module: wishlist, cart (add, update quantity, remove), checkout with delivery address, payment type (Cash on Delivery or a simulated online payment page), order placement that creates Order and Order_Details, applies offers, calculates CGST and SGST, and DECREASES stock. Add My Orders with status, cancel order (with reason and stock restored), return order (Order_Return and details), feedback and rating for purchased products, notifications list, and an invoice page the customer can download as PDF.
```

**Check:** a customer can place, cancel and return an order, and download an invoice.

### Step 9: Orders, delivery and reports
Admin order handling, the Delivery module and reports.

```text
Read PROJECT_CONTEXT.md. Build Admin order management (view orders, update status, handle cancel and return requests, verify payments, assign an order to a delivery person). Build the Delivery Person module: dashboard, profile, view assigned orders with shipping details, take order, update status (Shipped, Delivered), confirm delivery. Create notifications for order placed, assigned, shipped and delivered. Add Admin reports (sales, orders, inventory, low stock) with date filters and CSV export.
```

**Check:** the full order journey works from placement to delivery.

### Step 10: Testing, polish and viva material
Fix bugs, secure the app and prepare to present.

```text
Read PROJECT_CONTEXT.md. Review the whole project: test every role and flow and list bugs, then fix them. Check security (CSRF, role access, password hashing, no secrets in code), add form validation and friendly error pages (404/500), and make the UI responsive. Create a README with setup steps, a test-case table (id, module, input, expected, result), and a database backup file (pg_dump). Finally give me a viva Q and A sheet explaining the architecture, models, authentication, stock logic and how each module works in simple words.
```

**Check:** every flow passes and you can explain the project.

---

## 6. Quick Viva Answers

- **What is the project?** An online garment shop with four roles (Admin, Customer, Visitor, Delivery Person) that replaces the manual system of Yug Fashion.
- **Technology?** Django (Python) backend, PostgreSQL database, HTML, CSS, JavaScript and Bootstrap front-end.
- **Why PostgreSQL instead of MySQL?** It is free, reliable and works smoothly with Django. The table design stays the same.
- **How is security handled?** Hashed passwords, CSRF protection, role-based access, and secrets kept in a `.env` file.
- **How does stock stay correct?** Purchases increase stock; orders and purchase returns decrease it; cancelled orders restore it, all inside database transactions.
