from sqlalchemy import Column, Integer, ForeignKey

from ..db import Base


class Stock(Base):
    """
    Simple stock table linking products to branches with a quantity.
    This is intentionally very basic / dummy just for demo purposes.
    """

    __tablename__ = "stock"

    id = Column(Integer, primary_key=True, index=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity_litres = Column(Integer, nullable=False, default=0)


