from sqlalchemy.orm import Session
from app.models.models import User
from app.auth.auth import hash_password, verify_password


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, user):
    db_user = User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password)
    ) 
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user