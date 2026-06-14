from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional
from datetime import date

from app.db import get_db
from app.models.models import MLPrediction, CoffeeType
from app.schemas.schemas import MLPredictionCreate, MLPredictionOut
from app.auth.dependencies import get_current_user

router = APIRouter(tags=["Predictions"],dependencies=[Depends(get_current_user)])


# ───────────────────────── LIST ─────────────────────────
@router.get("/", response_model=List[MLPredictionOut])
def list_predictions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    coffee_id: Optional[int] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    db: Session = Depends(get_db),
):
    query = db.query(MLPrediction)

    if coffee_id is not None:
        query = query.filter(MLPrediction.coffee_id == coffee_id)

    if date_from:
        query = query.filter(MLPrediction.forecast_date >= date_from)

    if date_to:
        query = query.filter(MLPrediction.forecast_date <= date_to)

    return (
        query.order_by(MLPrediction.forecast_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# ───────────────────────── GET ONE ─────────────────────────
@router.get("/{prediction_id}", response_model=MLPredictionOut)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    pred = (
        db.query(MLPrediction)
        .filter(MLPrediction.prediction_id == prediction_id)
        .first()
    )

    if not pred:
        raise HTTPException(status_code=404, detail="Prediction introuvable")

    return pred


# ───────────────────────── CREATE ─────────────────────────
@router.post("/", response_model=MLPredictionOut, status_code=201)
def create_prediction(
    prediction: MLPredictionCreate,
    db: Session = Depends(get_db),
):
    coffee = (
        db.query(CoffeeType)
        .filter(CoffeeType.id_cafe == prediction.coffee_id)
        .first()
    )

    if not coffee:
        raise HTTPException(status_code=404, detail="Coffee type introuvable")

    db_pred = MLPrediction(**prediction.model_dump())
    db.add(db_pred)
    db.commit()
    db.refresh(db_pred)

    return db_pred


# ───────────────────────── BATCH CREATE ─────────────────────────
@router.post("/batch")
def create_predictions_batch(
    predictions: List[MLPredictionCreate],
    db: Session = Depends(get_db),
):

    # limite sécurité
    if len(predictions) > 100:
        raise HTTPException(
            status_code=400,
            detail="Maximum 100 prédictions par batch"
        )

    try:
        #  récupérer tous les coffee_id valides
        valid_coffee_ids = {
            c.id_cafe for c in db.query(CoffeeType.id_cafe).all()
        }

        db_preds = []

        for p in predictions:

            #  validation FK coffee_id
            if p.coffee_id not in valid_coffee_ids:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid coffee_id: {p.coffee_id}"
                )

            db_preds.append(MLPrediction(**p.model_dump()))

        db.add_all(db_preds)
        db.commit()

        return {
            "message": "Predictions saved successfully",
            "count": len(db_preds)
        }

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


# ───────────────────────── DELETE ─────────────────────────
@router.delete("/{prediction_id}", status_code=204)
def delete_prediction(prediction_id: int, db: Session = Depends(get_db)):
    pred = (
        db.query(MLPrediction)
        .filter(MLPrediction.prediction_id == prediction_id)
        .first()
    )

    if not pred:
        raise HTTPException(status_code=404, detail="Prediction introuvable")

    db.delete(pred)
    db.commit()
    return None