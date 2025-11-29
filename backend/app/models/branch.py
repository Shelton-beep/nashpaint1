from sqlalchemy import Column, Integer, String

from ..db import Base


class Branch(Base):
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)  # e.g. Nash Paints Chitungwiza
    city = Column(String, nullable=False, index=True)  # e.g. Harare
    area = Column(String, nullable=True, index=True)   # e.g. Chitungwiza, Msasa, Graniteside
    address = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    latitude = Column(String, nullable=True)   # dummy string coords
    longitude = Column(String, nullable=True)  # dummy string coords


