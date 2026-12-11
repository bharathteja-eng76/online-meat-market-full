# Meat Market (Django + PostgreSQL)
## Setup
```
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
# PostgreSQL (omit these to fall back to SQLite for a quick demo):
createdb meat_market
export DB_NAME=meat_market DB_USER=postgres DB_PASSWORD=yourpass DB_HOST=localhost
python manage.py makemigrations accounts catalog orders
python manage.py migrate
python manage.py seed
python manage.py createsuperuser      # optional, for /admin/
python manage.py runserver
```
Demo logins (password `meat12345`): `customer1`, `seller1`, `butcher1`. Coupon: `MEAT10`. Upload product images via seller dashboard or /admin/.
## Flow to test
customer1 adds an address (dashboard) → customizes a product, adds to cart, checks out → seller1 accepts the order and assigns butcher1 → butcher1 starts cutting, marks ready → seller1 dispatches and delivers → customer1 sees tracking and can review.
## Notes
Apps: accounts (users/roles/dashboards), catalog (categories, species, products, cuts, reviews, coupons), orders (cart, checkout, orders, mock payment). Production: set DEBUG=0, SECRET_KEY, ALLOWED_HOSTS.
