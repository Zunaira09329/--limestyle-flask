import os
import secrets
from pathlib import Path
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from models import Order, OrderItem, Product, db, seed_database

BASE_DIR = Path(__file__).resolve().parent
FREE_SHIPPING_THRESHOLD = 3000
STANDARD_SHIPPING_FEE = 250
CATEGORIES = ["Unstitched", "Pret", "Western", "Accessories"]
PAKISTAN_CITIES = [
    "Lahore",
    "Karachi",
    "Islamabad",
    "Rawalpindi",
    "Faisalabad",
    "Multan",
    "Peshawar",
    "Quetta",
    "Sialkot",
    "Gujranwala",
    "Hyderabad",
]

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(24))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{BASE_DIR / 'limestyle.db'}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()
    seed_database()


def format_pkr(value: int | float) -> str:
    return f"PKR {int(round(value)):,}"


app.jinja_env.filters["pkr"] = format_pkr


def get_cart() -> dict[str, int]:
    """Return session cart dict keyed as '<product_id>__<size>' -> quantity."""
    cart = session.get("cart", {})
    return cart if isinstance(cart, dict) else {}


def build_cart_context() -> dict:
    raw_cart = get_cart()
    items = []
    subtotal = 0
    item_count = 0

    for key, qty in list(raw_cart.items()):
        if "__" not in key:
            continue
        pid_str, size = key.split("__", 1)
        if not pid_str.isdigit():
            continue
        product = db.session.get(Product, int(pid_str))
        if not product:
            continue
        quantity = max(1, min(20, int(qty)))
        line_total = product.price_pkr * quantity
        subtotal += line_total
        item_count += quantity
        items.append(
            {
                "key": key,
                "product": product,
                "size": size,
                "quantity": quantity,
                "line_total": line_total,
            }
        )

    shipping = 0 if (subtotal == 0 or subtotal >= FREE_SHIPPING_THRESHOLD) else STANDARD_SHIPPING_FEE
    total = subtotal + shipping
    return {
        "items": items,
        "item_count": item_count,
        "subtotal": subtotal,
        "shipping": shipping,
        "total": total,
        "free_threshold": FREE_SHIPPING_THRESHOLD,
        "remaining_for_free": max(0, FREE_SHIPPING_THRESHOLD - subtotal),
    }


@app.context_processor
def inject_globals():
    cart_ctx = build_cart_context()
    return {
        "cart_count": cart_ctx["item_count"],
        "nav_categories": CATEGORIES,
    }


@app.route("/")
def home():
    category = request.args.get("category", "").strip()
    query = request.args.get("q", "").strip()

    products_query = Product.query
    if category and category.lower() != "all":
        products_query = products_query.filter(db.func.lower(Product.category) == category.lower())
    if query:
        pattern = f"%{query}%"
        products_query = products_query.filter(
            db.or_(
                Product.title.ilike(pattern),
                Product.subtitle.ilike(pattern),
                Product.category.ilike(pattern),
                Product.description.ilike(pattern),
                Product.fabric.ilike(pattern),
            )
        )

    products = products_query.order_by(Product.id.asc()).all()
    return render_template(
        "index.html",
        products=products,
        active_category=category or "All",
        search_query=query,
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id: int):
    product = db.get_or_404(Product, product_id)
    related = (
        Product.query.filter(Product.id != product.id)
        .order_by(Product.id.asc())
        .limit(4)
        .all()
    )
    return render_template("product.html", product=product, related=related)


@app.route("/cart")
def cart_view():
    return render_template("cart.html", cart=build_cart_context())


@app.route("/cart/add", methods=["POST"])
def cart_add():
    product_id = request.form.get("product_id", type=int)
    size = request.form.get("size", "").strip()
    quantity = request.form.get("quantity", default=1, type=int)

    product = db.get_or_404(Product, product_id)
    valid_sizes = product.size_list
    if size not in valid_sizes:
        size = valid_sizes[0]
    quantity = max(1, min(20, quantity))

    cart = get_cart()
    key = f"{product.id}__{size}"
    cart[key] = min(20, int(cart.get(key, 0)) + quantity)
    session["cart"] = cart
    session.modified = True

    flash(f"Added {product.title} ({size}) to your bag.", "success")
    return redirect(request.referrer or url_for("cart_view"))


@app.route("/cart/update", methods=["POST"])
def cart_update():
    key = request.form.get("item_key", "")
    quantity = request.form.get("quantity", default=1, type=int)
    cart = get_cart()

    if key in cart:
        if quantity <= 0:
            cart.pop(key, None)
            flash("Item removed from bag.", "info")
        else:
            cart[key] = min(20, quantity)
        session["cart"] = cart
        session.modified = True

    return redirect(url_for("cart_view"))


@app.route("/cart/remove", methods=["POST"])
def cart_remove():
    key = request.form.get("item_key", "")
    cart = get_cart()
    if key in cart:
        cart.pop(key, None)
        session["cart"] = cart
        session.modified = True
        flash("Item removed from bag.", "info")
    return redirect(url_for("cart_view"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart_ctx = build_cart_context()
    if not cart_ctx["items"]:
        flash("Your shopping bag is currently empty.", "info")
        return redirect(url_for("home"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        address = request.form.get("address", "").strip()

        if len(full_name) < 2 or len("".join(filter(str.isdigit, phone))) < 10 or len(address) < 8:
            flash("Please fill in your name, valid phone number, and complete delivery address.", "error")
            return render_template("checkout.html", cart=cart_ctx, cities=PAKISTAN_CITIES)

        count = Order.query.count()
        order_number = f"LS-{1001 + count}"

        order = Order(
            order_number=order_number,
            customer_name=full_name,
            phone=phone,
            city=city or "Lahore",
            address=address,
            payment_method="Cash on Delivery",
            subtotal_pkr=cart_ctx["subtotal"],
            shipping_pkr=cart_ctx["shipping"],
            total_pkr=cart_ctx["total"],
        )
        db.session.add(order)
        db.session.flush()

        for entry in cart_ctx["items"]:
            db.session.add(
                OrderItem(
                    order_id=order.id,
                    product_id=entry["product"].id,
                    product_title=entry["product"].title,
                    sku=entry["product"].sku,
                    size=entry["size"],
                    quantity=entry["quantity"],
                    unit_price_pkr=entry["product"].price_pkr,
                    line_total_pkr=entry["line_total"],
                )
            )

        db.session.commit()
        session["cart"] = {}
        session.modified = True
        return redirect(url_for("order_confirmation", order_number=order.order_number))

    return render_template("checkout.html", cart=cart_ctx, cities=PAKISTAN_CITIES)


@app.route("/order/<string:order_number>")
def order_confirmation(order_number: str):
    order = Order.query.filter_by(order_number=order_number).first_or_404()
    return render_template("confirmation.html", order=order)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
