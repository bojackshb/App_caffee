from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.auth.dependencies import get_current_user

from app.db import get_db

from app.models.models import (
    CoffeeSale,
    CoffeeType,
    Client,
    PaymentMode,
    PaymentTypeEnum,
)

from app.schemas.schemas import (
    KPISummary,
    RevenueByMonth,
    RevenueByCoffee,
    RevenueByTimeOfDay,
    RevenueByPayment,
)

router = APIRouter(
    tags=["Analytics"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "/kpis",
    response_model=KPISummary,
    summary="KPIs globaux du tableau de bord"
)
def get_kpis(db: Session = Depends(get_db)):
    total_revenue = db.query(func.sum(CoffeeSale.amount)).scalar() or 0
    total_tx = db.query(func.count(CoffeeSale.sale_id)).scalar() or 0

    avg_sale = float(total_revenue) / total_tx if total_tx > 0 else 0

    best = (
        db.query(
            CoffeeSale.month_name,
            func.sum(CoffeeSale.amount).label("revenue")
        )
        .group_by(CoffeeSale.month_name, CoffeeSale.month_sort)
        .order_by(func.sum(CoffeeSale.amount).desc())
        .first()
    )

    card_count = (
        db.query(func.count(CoffeeSale.sale_id))
        .join(
            PaymentMode,
            CoffeeSale.payment_id == PaymentMode.payment_id
        )
        .filter(PaymentMode.type == PaymentTypeEnum.card)
        .scalar()
        or 0
    )

    card_rate = (
        (card_count / total_tx) * 100
        if total_tx > 0
        else 0
    )

    top_coffee = (
        db.query(
            CoffeeType.nom_cafe,
            func.sum(CoffeeSale.amount).label("revenue")
        )
        .join(
            CoffeeSale,
            CoffeeType.id_cafe == CoffeeSale.coffee_id
        )
        .group_by(CoffeeType.nom_cafe)
        .order_by(func.sum(CoffeeSale.amount).desc())
        .first()
    )

    return KPISummary(
        total_revenue=round(float(total_revenue), 2),
        total_transactions=total_tx,
        avg_sale_value=round(avg_sale, 2),
        best_month=best.month_name if best else "N/A",
        best_month_revenue=round(float(best.revenue), 2) if best else 0,
        card_payment_rate=round(card_rate, 1),
        top_coffee=top_coffee.nom_cafe if top_coffee else "N/A",
    )


@router.get(
    "/revenue/by-month",
    response_model=List[RevenueByMonth]
)
def revenue_by_month(db: Session = Depends(get_db)):
    rows = (
        db.query(
            CoffeeSale.month_sort,
            CoffeeSale.month_name,
            func.sum(CoffeeSale.amount).label("total_revenue"),
            func.count(CoffeeSale.sale_id).label("total_sales"),
        )
        .group_by(
            CoffeeSale.month_sort,
            CoffeeSale.month_name
        )
        .order_by(CoffeeSale.month_sort)
        .all()
    )

    return [
        RevenueByMonth(
            month_sort=row.month_sort,
            month_name=row.month_name,
            total_revenue=float(row.total_revenue),
            total_sales=row.total_sales,
        )
        for row in rows
    ]


@router.get(
    "/revenue/by-coffee",
    response_model=List[RevenueByCoffee]
)
def revenue_by_coffee(db: Session = Depends(get_db)):
    rows = (
        db.query(
            CoffeeType.nom_cafe,
            func.sum(CoffeeSale.amount).label("total_revenue"),
            func.count(CoffeeSale.sale_id).label("total_sales"),
        )
        .join(
            CoffeeSale,
            CoffeeType.id_cafe == CoffeeSale.coffee_id
        )
        .group_by(CoffeeType.nom_cafe)
        .order_by(func.sum(CoffeeSale.amount).desc())
        .all()
    )

    return [
        RevenueByCoffee(
            coffee_name=row.nom_cafe,
            total_revenue=float(row.total_revenue),
            total_sales=row.total_sales,
        )
        for row in rows
    ]


@router.get(
    "/revenue/by-time-of-day",
    response_model=List[RevenueByTimeOfDay]
)
def revenue_by_time_of_day(db: Session = Depends(get_db)):
    rows = (
        db.query(
            CoffeeSale.time_of_day,
            func.sum(CoffeeSale.amount).label("total_revenue"),
            func.count(CoffeeSale.sale_id).label("total_sales"),
        )
        .filter(CoffeeSale.time_of_day.isnot(None))
        .group_by(CoffeeSale.time_of_day)
        .order_by(func.sum(CoffeeSale.amount).desc())
        .all()
    )

    return [
        RevenueByTimeOfDay(
            time_of_day=row.time_of_day,
            total_revenue=float(row.total_revenue),
            total_sales=row.total_sales,
        )
        for row in rows
    ]


@router.get(
    "/revenue/by-payment",
    response_model=List[RevenueByPayment]
)
def revenue_by_payment(db: Session = Depends(get_db)):
    total_sales_count = (
        db.query(func.count(CoffeeSale.sale_id)).scalar()
        or 1
    )

    rows = (
        db.query(
            PaymentMode.type,
            func.count(CoffeeSale.sale_id).label("total_sales"),
        )
        .join(
            CoffeeSale,
            PaymentMode.payment_id == CoffeeSale.payment_id
        )
        .group_by(PaymentMode.type)
        .all()
    )

    return [
        RevenueByPayment(
            payment_type=row.type.value,
            total_sales=row.total_sales,
            percentage=round(
                (row.total_sales / total_sales_count) * 100,
                2
            ),
        )
        for row in rows
    ]


@router.get("/sales/by-hour")
def sales_by_hour(db: Session = Depends(get_db)):
    rows = (
        db.query(
            CoffeeSale.hour,
            func.count(CoffeeSale.sale_id).label("count"),
            func.sum(CoffeeSale.amount).label("revenue"),
        )
        .group_by(CoffeeSale.hour)
        .order_by(CoffeeSale.hour)
        .all()
    )

    return [
        {
            "hour": row.hour,
            "count": row.count,
            "revenue": float(row.revenue),
        }
        for row in rows
    ]


@router.get("/top-clients")
def top_clients(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(
            Client.code_anonyme,
            func.count(CoffeeSale.sale_id).label("total_purchases"),
            func.sum(CoffeeSale.amount).label("total_spent"),
        )
        .join(
            CoffeeSale,
            Client.id_client == CoffeeSale.client_id
        )
        .group_by(Client.code_anonyme)
        .order_by(func.sum(CoffeeSale.amount).desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "client_code": row.code_anonyme,
            "total_purchases": row.total_purchases,
            "total_spent": float(row.total_spent),
        }
        for row in rows
    ]