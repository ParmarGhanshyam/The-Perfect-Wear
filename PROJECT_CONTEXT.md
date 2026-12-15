# The Perfect Wear — Project Context

- **Project**: The Perfect Wear — Online Garment Shopping Website, based on the manual system of Yug Fashion.
- **Stack**: Python 3.14, Django, PostgreSQL 18 (port 5432, database `perfect_wear_db`), HTML5, CSS3, JavaScript, Bootstrap 5 (dark, clean, responsive UI).
- **Roles**:
  - **Admin**: Manages customers, suppliers, delivery persons, categories, sub-categories, brands, features, products, purchases, purchase returns, orders, cancel/return orders, payments, offers, notifications, reports, feedback; assigns orders to delivery persons.
  - **Customer**: Login, profile, browse, search, offers, wishlist, cart, checkout, payment (COD or simulated online), cancel order, return order, notifications, feedback & rating, PDF invoice download.
  - **Visitor** (anonymous): Registration, view home/featured products, browse categories & sub-categories, search & filter products, view offers, view product details & ratings (cannot buy).
  - **Delivery Person**: Login, profile, view and take assigned orders, update delivery status, confirm delivery.
- **Apps & Tables**:
  - `accounts`: `State`, `City`, `Area`, `Company`, `Role`, `User` (custom `AbstractUser` with `Role` and `Area` FKs)
  - `catalog`: `Category`, `SubCategory` (`Sub_Category`), `Brand`, `Feature`, `ProductHasFeature` (`Product_Has_Feature`), `Offers`, `Product`, `ProductHasOffers` (`Product_Has_Offers`), `Image`
  - `purchase`: `Supplier`, `Purchase`, `PurchaseDetails` (`Purchase_Details`), `PurchaseReturn` (`Purchase_Return`), `PurchaseReturnDetails` (`Purchase_Return_Details`)
  - `sales`: `PaymentType` (`Payment_Type`), `Order`, `OrderDetails` (`Order_Details`), `OrderReturn` (`Order_Return`), `OrderReturnDetails` (`Order_Return_Details`), `Wishlist`, `Cart`, `FeedbackRating` (`Feedback_Rating`), `Notification`
  - `delivery`: `DeliveryPerson` (`Delivery_Person`), `DeliveryPersonDetails` (`Delivery_Person_Details`)
  - `reports`: Admin sales, orders, inventory, and low-stock reports with date filters and CSV export.
- **Data Dictionary Fixes Applied**:
  1. `Order`: `Order_Status` (CharField with choices: Pending, Confirmed, Shipped, Delivered, Cancelled), `SGST` (fixed typo `SGDT`), `Cancel_Date` (nullable DateField).
  2. `Image`: includes `ImageField` (`image`) linked to `Product` (and optional `Offer`).
  3. Phone & GST numbers stored as `CharField` (not `Int(10)`).
  4. `Purchase`: explicit `Purchase_Id` primary key.
  5. Composite-key join/detail tables use `unique_together` / `UniqueConstraint` (`ProductHasFeature`, `ProductHasOffers`, `OrderDetails`, `PurchaseDetails`, `PurchaseReturnDetails`, `OrderReturnDetails`, `Cart`, `Wishlist`, `FeedbackRating`).
  6. Passwords hashed via Django authentication (`AbstractUser`).
  7. Added `Notification` model in `sales`.
- **Security & Integrity Rules**:
  - Passwords hashed with Django's password hashers.
  - CSRF protection enabled across all POST forms.
  - Role-based access decorators (`admin_required`, `customer_required`, `delivery_required`).
  - Atomic stock updates (`transaction.atomic()` + `select_for_update()`) on purchase receipt, purchase return, order placement, order cancellation, and order return.
  - Database password and `SECRET_KEY` kept strictly in `.env` (gitignored).
