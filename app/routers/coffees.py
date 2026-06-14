from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.models import CoffeeType
from app.schemas.schemas import CoffeeTypeCreate, CoffeeTypeOut

router = APIRouter(
    tags=["Coffees"],
     dependencies=[Depends(get_current_user)]
)


@router.get("/", response_model=List[CoffeeTypeOut], summary="Lister les types de café")
def list_coffees(db: Session = Depends(get_db)):
    return db.query(CoffeeType).all()


@router.get("/{coffee_id}", response_model=CoffeeTypeOut, summary="Détail d'un café")
def get_coffee(coffee_id: int, db: Session = Depends(get_db)):
    coffee = db.query(CoffeeType).filter(CoffeeType.id_cafe == coffee_id).first()
    if not coffee:
        raise HTTPException(status_code=404, detail="Café introuvable")
    return coffee


@router.post("/", response_model=CoffeeTypeOut, status_code=201, summary="Ajouter un café")
def create_coffee(coffee: CoffeeTypeCreate, db: Session = Depends(get_db)):
    db_coffee = CoffeeType(**coffee.model_dump())
    db.add(db_coffee)
    db.commit()
    db.refresh(db_coffee)
    return db_coffee


@router.put("/{coffee_id}", response_model=CoffeeTypeOut, summary="Modifier un café")
def update_coffee(coffee_id: int, coffee: CoffeeTypeCreate, db: Session = Depends(get_db)):
    db_coffee = db.query(CoffeeType).filter(CoffeeType.id_cafe == coffee_id).first()
    if not db_coffee:
        raise HTTPException(status_code=404, detail="Café introuvable")

    for key, value in coffee.model_dump().items():
        setattr(db_coffee, key, value)

    db.commit()
    db.refresh(db_coffee)
    return db_coffee


@router.delete("/{coffee_id}", status_code=204, summary="Supprimer un café")
def delete_coffee(coffee_id: int, db: Session = Depends(get_db)):
    db_coffee = db.query(CoffeeType).filter(CoffeeType.id_cafe == coffee_id).first()
    if not db_coffee:
        raise HTTPException(status_code=404, detail="Café introuvable")

    db.delete(db_coffee)
    db.commit()
    return None