from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
import enum


# ==========================================================
# ENUMS
# ==========================================================

class RoleEnum(str, enum.Enum):
    admin = "admin"
    manager = "manager"


class PaymentTypeEnum(str, enum.Enum):
    card = "card"
    cash = "cash"


# ==========================================================
# USER
# ==========================================================

class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: RoleEnum = RoleEnum.manager


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    user_id: int

    class Config:
        from_attributes = True


# ==========================================================
# COFFEE TYPE
# ==========================================================

class CoffeeTypeBase(BaseModel):
    nom_cafe: str
    categorie: Optional[str] = None
    prix_base: Optional[Decimal] = None


class CoffeeTypeCreate(CoffeeTypeBase):
    pass


class CoffeeTypeOut(CoffeeTypeBase):
    id_cafe: int

    class Config:
        from_attributes = True


# ==========================================================
# CLIENT
# ==========================================================

class ClientBase(BaseModel):
    code_anonyme: Optional[str] = None


class ClientCreate(ClientBase):
    pass


class ClientOut(ClientBase):
    id_client: int

    class Config:
        from_attributes = True


# ==========================================================
# PAYMENT MODE
# ==========================================================

class PaymentModeBase(BaseModel):
    type: PaymentTypeEnum


class PaymentModeCreate(PaymentModeBase):
    pass


class PaymentModeOut(PaymentModeBase):
    payment_id: int

    class Config:
        from_attributes = True


# ==========================================================
# COFFEE SALE
# ==========================================================

class CoffeeSaleBase(BaseModel):
    sale_date: date
    hour: int
    amount: Decimal
    coffee_id: int
    payment_id: Optional[int] = None
    client_id: Optional[int] = None
    time_of_day: Optional[str] = None
    month_name: Optional[str] = None
    month_sort: Optional[int] = None
    weekday_sort: Optional[int] = None


class CoffeeSaleCreate(CoffeeSaleBase):
    pass


class CoffeeSaleUpdate(BaseModel):
    sale_date: Optional[date] = None
    hour: Optional[int] = None
    amount: Optional[Decimal] = None
    coffee_id: Optional[int] = None
    payment_id: Optional[int] = None
    client_id: Optional[int] = None
    time_of_day: Optional[str] = None
    month_name: Optional[str] = None
    month_sort: Optional[int] = None
    weekday_sort: Optional[int] = None


class CoffeeSaleOut(CoffeeSaleBase):
    sale_id: int
    coffee: Optional[CoffeeTypeOut] = None
    payment: Optional[PaymentModeOut] = None
    client: Optional[ClientOut] = None

    class Config:
        from_attributes = True


# ==========================================================
# ML PREDICTION
# ==========================================================

class MLPredictionBase(BaseModel):
    forecast_date: date
    predicted_price: Decimal
    confidence: Optional[float] = None
    coffee_id: int
    sale_id: Optional[int] = None


class MLPredictionCreate(MLPredictionBase):
    pass


class MLPredictionOut(MLPredictionBase):
    prediction_id: int
    coffee: Optional[CoffeeTypeOut] = None

    class Config:
        from_attributes = True


# ==========================================================
# REPORT
# ==========================================================

class ReportBase(BaseModel):
    period: str
    total_sales: Decimal
    generated_by: Optional[int] = None
    notes: Optional[str] = None


class ReportCreate(ReportBase):
    pass


class ReportOut(ReportBase):
    report_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==========================================================
# ANALYTICS
# ==========================================================

class RevenueByMonth(BaseModel):
    month_sort: int
    month_name: str
    total_revenue: float
    total_sales: int


class RevenueByCoffee(BaseModel):
    coffee_name: str
    total_revenue: float
    total_sales: int


class RevenueByTimeOfDay(BaseModel):
    time_of_day: str
    total_revenue: float
    total_sales: int


class RevenueByPayment(BaseModel):
    payment_type: str
    total_sales: int
    percentage: float


class KPISummary(BaseModel):
    total_revenue: float
    total_transactions: int
    avg_sale_value: float
    best_month: str
    best_month_revenue: float
    card_payment_rate: float
    top_coffee: str