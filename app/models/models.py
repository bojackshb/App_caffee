from sqlalchemy import Column, Integer, String, DECIMAL, Date, DateTime, Enum, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db import Base
import enum


class RoleEnum(str, enum.Enum):
    admin = "admin"
    manager = "manager"


class PaymentTypeEnum(str, enum.Enum):
    card = "card"
    cash = "cash"


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.manager)
    password_hash = Column(String(255), nullable=False)

    reports = relationship("Report", back_populates="generated_by_user")


class CoffeeType(Base):
    __tablename__ = "cafe"

    id_cafe = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nom_cafe = Column(String(100), nullable=False)
    categorie = Column(String(50), nullable=True)
    prix_base = Column(DECIMAL(10, 2), nullable=True)

    sales = relationship("CoffeeSale", back_populates="coffee")
    predictions = relationship("MLPrediction", back_populates="coffee")


class Client(Base):
    __tablename__ = "client"

    id_client = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code_anonyme = Column(String(100), nullable=True, unique=True)

    sales = relationship("CoffeeSale", back_populates="client")


class PaymentMode(Base):
    __tablename__ = "payment_mode"

    payment_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(Enum(PaymentTypeEnum), nullable=False)

    sales = relationship("CoffeeSale", back_populates="payment")


class CoffeeSale(Base):
    __tablename__ = "coffee_sales"

    sale_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sale_date = Column(Date, nullable=False)
    hour = Column(Integer, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    coffee_id = Column(Integer, ForeignKey("cafe.id_cafe"), nullable=False)
    payment_id = Column(Integer, ForeignKey("payment_mode.payment_id"), nullable=True)
    client_id = Column(Integer, ForeignKey("client.id_client"), nullable=True)
    time_of_day = Column(String(20), nullable=True)
    month_name = Column(String(20), nullable=True)
    month_sort = Column(Integer, nullable=True)
    weekday_sort = Column(Integer, nullable=True)

    coffee = relationship("CoffeeType", back_populates="sales")
    payment = relationship("PaymentMode", back_populates="sales")
    client = relationship("Client", back_populates="sales")
    prediction = relationship("MLPrediction", back_populates="sale", uselist=False)


class MLPrediction(Base):
    __tablename__ = "ml_predictions"

    prediction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    forecast_date = Column(Date, nullable=False)
    predicted_price = Column(DECIMAL(10, 2), nullable=False)
    confidence = Column(Float, nullable=True)
    coffee_id = Column(Integer, ForeignKey("cafe.id_cafe"), nullable=False)
    sale_id = Column(Integer, ForeignKey("coffee_sales.sale_id"), nullable=True)

    coffee = relationship("CoffeeType", back_populates="predictions")
    sale = relationship("CoffeeSale", back_populates="prediction")


class Report(Base):
    __tablename__ = "reports"

    report_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    period = Column(String(50), nullable=False)
    total_sales = Column(DECIMAL(10, 2), nullable=False)
    generated_by = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    created_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    generated_by_user = relationship("User", back_populates="reports")
