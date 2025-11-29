from sqlalchemy import Column, Integer, String, Float

from ..db import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    line = Column(String, nullable=False)  # Decorative, Industrial, Automotive, etc.
    type = Column(String, nullable=False)  # e.g. Acrylic, Enamel
    finish = Column(String, nullable=True)  # e.g. Matt, Silk, Gloss
    base = Column(String, nullable=True)  # e.g. Water-based, Solvent-based
    color_name = Column(String, nullable=True)
    color_hex = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    coverage_m2_per_litre = Column(Float, nullable=True, default=11.0)
    price = Column(Float, nullable=True)  # Price in local currency
    purchase_link = Column(String, nullable=True)  # URL to purchase page


