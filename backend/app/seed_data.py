from sqlalchemy.orm import Session

from .db import Base, engine, SessionLocal
from .models.product import Product
from .models.branch import Branch
from .models.stock import Stock
from .services.rag_service import index_products


def seed_products(db: Session):
    if db.query(Product).count() > 0:
        return

    samples = [
        Product(
            name="Nash Decorative Interior Matt White",
            description="Premium interior matt finish for walls and ceilings.",
            line="Decorative",
            type="Acrylic",
            finish="Matt",
            base="Water-based",
            color_name="Classic White",
            color_hex="#FFFFFF",
            image_url="https://example.com/images/decorative-matt-white.png",
            coverage_m2_per_litre=12.0,
            price=45.99,
            purchase_link="https://nashpaints.com/products/decorative-matt-white",
        ),
        Product(
            name="Nash Decorative Silk Vinyl",
            description="Washable silk vinyl for high-traffic interiors.",
            line="Decorative",
            type="Acrylic",
            finish="Silk",
            base="Water-based",
            color_name="Soft Cream",
            color_hex="#F5E9D5",
            image_url="https://example.com/images/decorative-silk-cream.png",
            coverage_m2_per_litre=11.0,
            price=52.99,
            purchase_link="https://nashpaints.com/products/decorative-silk-cream",
        ),
        Product(
            name="Nash Automotive 2K Solid Red",
            description="High-gloss 2K automotive topcoat for vehicles.",
            line="Automotive",
            type="2K Urethane",
            finish="High Gloss",
            base="Solvent-based",
            color_name="Nash Red",
            color_hex="#E1251B",
            image_url="https://example.com/images/auto-red.png",
            coverage_m2_per_litre=10.0,
            price=89.99,
            purchase_link="https://nashpaints.com/products/automotive-red",
        ),
        Product(
            name="Nash Woodline Clear Varnish",
            description="Protective clear varnish for wood surfaces.",
            line="Woodline",
            type="Varnish",
            finish="Gloss",
            base="Solvent-based",
            color_name="Clear",
            color_hex="#D2A679",
            image_url="https://example.com/images/woodline-varnish.png",
            coverage_m2_per_litre=11.0,
            price=38.99,
            purchase_link="https://nashpaints.com/products/woodline-varnish",
        ),
        Product(
            name="Nash Universal Acrylic Primer",
            description="Multi-surface acrylic primer for interior and exterior.",
            line="Accessories",
            type="Primer",
            finish="Matt",
            base="Water-based",
            color_name="Primer White",
            color_hex="#F8F8F8",
            image_url="https://example.com/images/acrylic-primer.png",
            coverage_m2_per_litre=9.0,
            price=32.99,
            purchase_link="https://nashpaints.com/products/universal-primer",
        ),
        Product(
            name="Nash Industrial Roof Coating Charcoal",
            description="Weather-resistant roof coating for exterior roofs. Provides excellent protection against UV and water damage.",
            line="Industrial",
            type="Acrylic",
            finish="Matt",
            base="Water-based",
            color_name="Charcoal Black",
            color_hex="#2C2C2C",
            image_url="https://example.com/images/roof-charcoal.png",
            coverage_m2_per_litre=8.0,
            price=65.99,
            purchase_link="https://nashpaints.com/products/roof-coating-charcoal",
        ),
        Product(
            name="Nash Industrial Roof Coating Slate Blue",
            description="Durable exterior roof paint with excellent weather resistance. Perfect for gray houses.",
            line="Industrial",
            type="Acrylic",
            finish="Matt",
            base="Water-based",
            color_name="Slate Blue",
            color_hex="#708090",
            image_url="https://example.com/images/roof-slate-blue.png",
            coverage_m2_per_litre=8.0,
            price=65.99,
            purchase_link="https://nashpaints.com/products/roof-coating-slate-blue",
        ),
        Product(
            name="Nash Decorative Exterior Matt Forest Green",
            description="Premium exterior matt paint for walls and roofs. Weather-resistant and fade-resistant.",
            line="Decorative",
            type="Acrylic",
            finish="Matt",
            base="Water-based",
            color_name="Forest Green",
            color_hex="#228B22",
            image_url="https://example.com/images/exterior-forest-green.png",
            coverage_m2_per_litre=11.0,
            price=58.99,
            purchase_link="https://nashpaints.com/products/exterior-forest-green",
        ),
        Product(
            name="Nash Decorative Exterior Matt Terracotta",
            description="Warm terracotta exterior paint perfect for roofs. Provides excellent coverage and durability.",
            line="Decorative",
            type="Acrylic",
            finish="Matt",
            base="Water-based",
            color_name="Terracotta",
            color_hex="#E2725B",
            image_url="https://example.com/images/exterior-terracotta.png",
            coverage_m2_per_litre=11.0,
            price=58.99,
            purchase_link="https://nashpaints.com/products/exterior-terracotta",
        ),
    ]

    db.add_all(samples)
    db.commit()


def seed_branches(db: Session):
    """
    Dummy Nash Paints branches with rough locations.
    These are illustrative only, not real branch data.
    """
    if db.query(Branch).count() > 0:
        return

    branches = [
        Branch(
            name="Nash Paints Chitungwiza Makoni",
            city="Harare",
            area="Chitungwiza",
            address="Near Makoni Shopping Centre, Chitungwiza",
            phone="+263 77 000 0001",
            latitude="-17.9930",
            longitude="31.0480",
        ),
        Branch(
            name="Nash Paints Chitungwiza Town Centre",
            city="Harare",
            area="Chitungwiza",
            address="Chitungwiza Town Centre, Seke Road",
            phone="+263 77 000 0002",
            latitude="-18.0000",
            longitude="31.0600",
        ),
        Branch(
            name="Nash Paints Msasa",
            city="Harare",
            area="Msasa",
            address="Msasa Industrial, Harare",
            phone="+263 77 000 0003",
            latitude="-17.8290",
            longitude="31.1140",
        ),
        Branch(
            name="Nash Paints Graniteside",
            city="Harare",
            area="Graniteside",
            address="Graniteside Industrial Area, Harare",
            phone="+263 77 000 0004",
            latitude="-17.8630",
            longitude="31.0440",
        ),
    ]

    db.add_all(branches)
    db.commit()


def seed_stock(db: Session):
    """
    Dummy stock levels for each branch and a few key products.
    Quantities are in litres and purely illustrative.
    """
    if db.query(Stock).count() > 0:
        return

    branches = db.query(Branch).all()
    products = db.query(Product).all()

    # Build simple lookup maps
    branch_by_area = {b.area: b for b in branches if b.area}
    product_by_name = {p.name: p for p in products}

    stock_rows: list[Stock] = []

    def add_stock(area: str, product_name: str, qty: int):
        branch = branch_by_area.get(area)
        product = product_by_name.get(product_name)
        if not branch or not product:
            return
        stock_rows.append(
            Stock(
                branch_id=branch.id,
                product_id=product.id,
                quantity_litres=qty,
            )
        )

    # Chitungwiza branches – strong on decorative exteriors and roof coatings
    add_stock(
        "Chitungwiza",
        "Nash Decorative Exterior Matt Forest Green",
        420,
    )
    add_stock(
        "Chitungwiza",
        "Nash Decorative Exterior Matt Terracotta",
        380,
    )
    add_stock(
        "Chitungwiza",
        "Nash Industrial Roof Coating Charcoal",
        260,
    )
    add_stock(
        "Chitungwiza",
        "Nash Industrial Roof Coating Slate Blue",
        240,
    )
    add_stock(
        "Chitungwiza",
        "Nash Universal Acrylic Primer",
        300,
    )

    # Msasa – broader range including automotive and woodline
    add_stock(
        "Msasa",
        "Nash Decorative Interior Matt White",
        500,
    )
    add_stock(
        "Msasa",
        "Nash Decorative Silk Vinyl",
        460,
    )
    add_stock(
        "Msasa",
        "Nash Automotive 2K Solid Red",
        150,
    )
    add_stock(
        "Msasa",
        "Nash Woodline Clear Varnish",
        210,
    )

    # Graniteside – strong on industrial and primers
    add_stock(
        "Graniteside",
        "Nash Industrial Roof Coating Charcoal",
        320,
    )
    add_stock(
        "Graniteside",
        "Nash Industrial Roof Coating Slate Blue",
        310,
    )
    add_stock(
        "Graniteside",
        "Nash Universal Acrylic Primer",
        420,
    )

    if stock_rows:
        db.add_all(stock_rows)
        db.commit()


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_products(db)
        seed_branches(db)
        seed_stock(db)
        # Build vector index for products
        index_products(db)
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()


