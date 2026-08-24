from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from ss22.bai2.app.database import Base


class MedicalStaff(Base):
    __tablename__ = "medical_staff"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    username = Column(
        String(100),
        unique=True,
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    role = Column(
        String(20),
        nullable=False
    )