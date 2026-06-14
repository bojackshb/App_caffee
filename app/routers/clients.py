from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.auth.dependencies import get_current_user

from app.db import get_db
from app.models.models import Client, CoffeeSale
from app.schemas.schemas import ClientCreate, ClientOut

router = APIRouter(tags=["Clients"], dependencies=[Depends(get_current_user)])


# ───────────────────────────────
# LIST CLIENTS
# ───────────────────────────────
@router.get("/", response_model=List[ClientOut])
def list_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return db.query(Client).offset(skip).limit(limit).all()


# ───────────────────────────────
# GET CLIENT
# ───────────────────────────────
@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id_client == client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client introuvable")

    return client


# ───────────────────────────────
# CLIENT SALES SUMMARY (SAFE)
# ───────────────────────────────
@router.get("/{client_id}/sales")
def get_client_sales(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id_client == client_id).first()

    if not client:
        raise HTTPException(status_code=404, detail="Client introuvable")

    sales = db.query(CoffeeSale).filter(
        CoffeeSale.client_id == client_id
    ).all()

    total_spent = db.query(func.sum(CoffeeSale.amount)).filter(
        CoffeeSale.client_id == client_id
    ).scalar() or 0

    return {
        "client": {
            "id_client": client.id_client,
            "code_anonyme": client.code_anonyme,
        },
        "total_purchases": len(sales),
        "total_spent": float(total_spent),
        "sales": [
            {
                "sale_id": s.sale_id,
                "amount": float(s.amount),
                "sale_date": str(s.sale_date),
                "hour": s.hour,
            }
            for s in sales
        ],
    }


# ───────────────────────────────
# CREATE CLIENT
# ───────────────────────────────
@router.post("/", response_model=ClientOut, status_code=201)
def create_client(client: ClientCreate, db: Session = Depends(get_db)):
    if db.query(Client).filter(Client.code_anonyme == client.code_anonyme).first():
        raise HTTPException(status_code=400, detail="Code anonyme déjà utilisé")
    
    db_client = Client(**client.model_dump())

    db.add(db_client)
    db.commit()
    db.refresh(db_client)

    return db_client