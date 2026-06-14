from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date

from app.db import get_db
from app.models.models import CoffeeSale, CoffeeType, PaymentMode,Client
from app.schemas.schemas import CoffeeSaleCreate, CoffeeSaleOut
from app.auth.dependencies import get_current_user

router = APIRouter(tags=["Sales"],dependencies=[Depends(get_current_user)])


# ───────────────────────── LIST ─────────────────────────
@router.get("/", response_model=List[CoffeeSaleOut])
def list_sales(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    coffee_id: Optional[int] = None,
    time_of_day: Optional[str] = None,
    payment_type: Optional[str] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(CoffeeSale)

    if coffee_id is not None:
        query = query.filter(CoffeeSale.coffee_id == coffee_id)

    if time_of_day:
        query = query.filter(CoffeeSale.time_of_day == time_of_day)

    if payment_type:
        query = query.join(PaymentMode).filter(PaymentMode.type == payment_type)

    if date_from:
        query = query.filter(CoffeeSale.sale_date >= date_from)

    if date_to:
        query = query.filter(CoffeeSale.sale_date <= date_to)

    return (
        query.order_by(CoffeeSale.sale_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# ───────────────────────── GET ONE ─────────────────────────
@router.get("/{sale_id}", response_model=CoffeeSaleOut)
def get_sale(sale_id: int, db: Session = Depends(get_db)):
    sale = (
        db.query(CoffeeSale)
        .filter(CoffeeSale.sale_id == sale_id)
        .first()
    )

    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    return sale


# ───────────────────────── CREATE ─────────────────────────
@router.post("/", response_model=CoffeeSaleOut, status_code=201)
def create_sale(sale: CoffeeSaleCreate, db: Session = Depends(get_db)):

    coffee = db.query(CoffeeType).filter(
        CoffeeType.id_cafe == sale.coffee_id
    ).first()

    if not coffee:
        raise HTTPException(status_code=404, detail="Coffee type not found")

    if sale.client_id is not None:
        client = db.query(Client).filter(
            Client.id_client == sale.client_id
        ).first()
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")

    if sale.payment_id is not None:
        payment = db.query(PaymentMode).filter(
            PaymentMode.payment_id == sale.payment_id
        ).first()
        if not payment:
            raise HTTPException(status_code=404, detail="Payment mode not found")

    db_sale = CoffeeSale(**sale.model_dump())

    db.add(db_sale)
    db.commit()
    db.refresh(db_sale)

    return db_sale


# ───────────────────────── UPDATE ─────────────────────────
@router.put("/{sale_id}", response_model=CoffeeSaleOut)
def update_sale(
    sale_id: int,
    sale: CoffeeSaleCreate,
    db: Session = Depends(get_db),
):
    db_sale = (
        db.query(CoffeeSale)
        .filter(CoffeeSale.sale_id == sale_id)
        .first()
    )

    if not db_sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    for key, value in sale.model_dump().items():
        setattr(db_sale, key, value)

    db.commit()
    db.refresh(db_sale)

    return db_sale


# ───────────────────────── DELETE ─────────────────────────
@router.delete("/{sale_id}", status_code=204)
def delete_sale(sale_id: int, db: Session = Depends(get_db)):
    db_sale = (
        db.query(CoffeeSale)
        .filter(CoffeeSale.sale_id == sale_id)
        .first()
    )

    if not db_sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    db.delete(db_sale)
    db.commit()
    return None


# ───────────────────────── COUNT ─────────────────────────
@router.get("/count/total")
def count_sales(db: Session = Depends(get_db)):
    total = db.query(func.count(CoffeeSale.sale_id)).scalar() or 0
    return {"total_sales": total}