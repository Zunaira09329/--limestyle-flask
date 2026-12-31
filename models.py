from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(32), unique=True, nullable=False)
    title = db.Column(db.String(140), nullable=False)
    subtitle = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    price_pkr = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=False)
    fabric = db.Column(db.Text, nullable=False)
    care_instructions = db.Column(db.Text, nullable=False)
    color_name = db.Column(db.String(60), nullable=False)
    pieces = db.Column(db.String(40), nullable=False, default="1 Piece")
    sizes = db.Column(db.String(60), nullable=False, default="XS,S,M,L")
    image_url = db.Column(db.String(500), nullable=False)
    tag = db.Column(db.String(40), nullable=True)

    @property
    def size_list(self) -> list[str]:
        return [s.strip() for s in self.sizes.split(",") if s.strip()]


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(32), unique=True, nullable=False, index=True)
    customer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    address = db.Column(db.Text, nullable=False)
    payment_method = db.Column(db.String(40), nullable=False, default="Cash on Delivery")
    subtotal_pkr = db.Column(db.Integer, nullable=False)
    shipping_pkr = db.Column(db.Integer, nullable=False)
    total_pkr = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    items = db.relationship("OrderItem", backref="order", cascade="all, delete-orphan")


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    product_title = db.Column(db.String(140), nullable=False)
    sku = db.Column(db.String(32), nullable=False)
    size = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price_pkr = db.Column(db.Integer, nullable=False)
    line_total_pkr = db.Column(db.Integer, nullable=False)


SEED_PRODUCTS = [
    {
        "sku": "LS-UN-101",
        "title": "Ivory Botanical Embroidered Lawn",
        "subtitle": "3-Piece Embroidered Lawn & Organza Dupatta",
        "category": "Unstitched",
        "price_pkr": 5450,
        "description": (
            "Finely combed Pakistani lawn finished with delicate sage and stone botanical "
            "threadwork along the neckline, front panel, and hem. Paired with a featherlight "
            "embroidered organza dupatta and dyed cotton trousers."
        ),
        "fabric": "Shirt: 100% Lawn (2.5m) | Dupatta: Embroidered Organza (2.5m) | Trouser: Cambric (2.5m)",
        "care_instructions": "Dry clean recommended. Steam iron on reverse at low heat.",
        "color_name": "Ivory & Sage",
        "pieces": "3 Piece",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_unstitched_lawn_1798713397108.jpg",
        "tag": "New Arrival",
    },
    {
        "sku": "LS-PR-204",
        "title": "Sage Tonal Embroidered Kurta",
        "subtitle": "Straight-Cut Cotton Kurta with Slit Neckline",
        "category": "Pret",
        "price_pkr": 3690,
        "description": (
            "Tailored in breathable slub cotton, this muted sage kurta balances clean straight "
            "architecture with understated tonal placket embroidery."
        ),
        "fabric": "100% Breathable Slub Cotton (Unlined)",
        "care_instructions": "Cold gentle machine wash separately with mild detergent. Dry in shade.",
        "color_name": "Muted Sage",
        "pieces": "1 Piece Shirt",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_pret_sage_1798713397504.jpg",
        "tag": "Best Seller",
    },
    {
        "sku": "LS-WS-308",
        "title": "Oatmeal Relaxed Linen Shirt",
        "subtitle": "Oversized Button-Down Woven Linen Top",
        "category": "Western",
        "price_pkr": 3250,
        "description": (
            "A crisp modern staple cut in pure washed linen with dropped shoulders, mother-of-pearl "
            "buttons, and a gently curved hem."
        ),
        "fabric": "100% Pure Washed Linen (155 GSM)",
        "care_instructions": "Hand wash or delicate cycle in cold water. Hang dry while slightly damp.",
        "color_name": "Oatmeal Stone",
        "pieces": "1 Piece Top",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_western_linen_1798713397553.jpg",
        "tag": "New Arrival",
    },
    {
        "sku": "LS-AC-402",
        "title": "Structured Tote & Silk Scarf Set",
        "subtitle": "Matte Vegan Leather Tote with Botanical Scarf",
        "category": "Accessories",
        "price_pkr": 4290,
        "description": (
            "An architectural top-handle tote crafted in smooth matte vegan leather featuring a "
            "detachable shoulder strap, paired with a botanical printed twill scarf."
        ),
        "fabric": "Bag: Matte Vegan Leather | Scarf: Silk-Blend Twill (70x70 cm)",
        "care_instructions": "Wipe bag clean with a soft dry cloth. Dry clean scarf only.",
        "color_name": "Matte Noir",
        "pieces": "2 Piece Set",
        "sizes": "One Size",
        "image_url": "/static/images/prod_accessories_tote_1798713398181.jpg",
        "tag": "Limited Edit",
    },
    {
        "sku": "LS-PR-211",
        "title": "Charcoal Piped Tunic Set",
        "subtitle": "2-Piece Cotton-Silk Tunic & Straight Trousers",
        "category": "Pret",
        "price_pkr": 4850,
        "description": (
            "Architectural minimalism defines this charcoal cotton-silk co-ord, accented with crisp "
            "geometric ivory piping along the collar and wide cuffs."
        ),
        "fabric": "Cotton-Silk Blend (2-Piece Matching Set)",
        "care_instructions": "Dry clean preferred to keep ivory piping crisp. Cool iron inside out.",
        "color_name": "Deep Charcoal",
        "pieces": "2 Piece Set",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_pret_charcoal_1798713398277.jpg",
        "tag": None,
    },
    {
        "sku": "LS-UN-114",
        "title": "Noir Organza Festive 3-Piece",
        "subtitle": "Jacquard Lawn Shirt with Tilla Border Dupatta",
        "category": "Unstitched",
        "price_pkr": 6950,
        "description": (
            "An understated evening ensemble weaving tonal matte-black jacquard motifs against fine "
            "cotton-lawn, anchored by a sheer organza dupatta."
        ),
        "fabric": "Shirt: Jacquard Lawn (2.75m) | Dupatta: Organza (2.5m) | Trouser: Cotton (2.5m)",
        "care_instructions": "Dry clean only. Store folded in muslin cloth.",
        "color_name": "Obsidian Noir",
        "pieces": "3 Piece",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_unstitched_lawn_1798713397108.jpg",
        "tag": None,
    },
    {
        "sku": "LS-WS-319",
        "title": "Olive Pleated Wide-Leg Trousers",
        "subtitle": "High-Waist Tailored Twill Palazzo Trousers",
        "category": "Western",
        "price_pkr": 3450,
        "description": (
            "Double front pleats and a clean concealed waistband lend effortless vertical drape to "
            "these olive cotton-twill trousers."
        ),
        "fabric": "97% Combed Cotton Twill, 3% Elastane",
        "care_instructions": "Machine wash cold inside out. Hang dry.",
        "color_name": "Moss Olive",
        "pieces": "1 Piece Bottom",
        "sizes": "XS,S,M,L",
        "image_url": "/static/images/prod_western_linen_1798713397553.jpg",
        "tag": None,
    },
    {
        "sku": "LS-AC-415",
        "title": "Hand-Blocked Silk Blend Stole",
        "subtitle": "Artisan Botanical Print Wrap (210 x 90 cm)",
        "category": "Accessories",
        "price_pkr": 1950,
        "description": (
            "Hand-finished with delicate selvedge hems and muted stone-green botanical block prints "
            "over warm sand silk-modal."
        ),
        "fabric": "60% Modal, 40% Mulberry Silk Blend",
        "care_instructions": "Dry clean only. Steam lightly on silk setting.",
        "color_name": "Warm Sand",
        "pieces": "1 Piece Stole",
        "sizes": "One Size",
        "image_url": "/static/images/prod_accessories_tote_1798713398181.jpg",
        "tag": None,
    },
]


def seed_database() -> None:
    """Populate 8 realistic Pakistani fashion products on first run."""
    if Product.query.first() is not None:
        return
    for item in SEED_PRODUCTS:
        db.session.add(Product(**item))
    db.session.commit()
