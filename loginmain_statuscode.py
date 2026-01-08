from fastapi import FastAPI, HTTPException, Depends, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError
import bcrypt

from logindb import SessionLocal, engine, Base
from loginmodels import User
from schemas import UserCreate, UserLogin, UserUpdatePut, UserUpdatePatch

app = FastAPI()
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def hash_password(password: str) -> str:
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) > 72:
        raise HTTPException(status_code=422, detail="Password too long (bcrypt max 72 bytes).")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pw_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) > 72:
        return False
    return bcrypt.checkpw(pw_bytes, hashed_password.encode("utf-8"))


@app.post("/register", status_code=201)
def register(user: UserCreate, db: Session = Depends(get_db)):
    try:
        existing_user = db.query(User).filter(User.username == user.username).first()
        if existing_user:
            raise HTTPException(status_code=409, detail="User already exists")

        new_user = User(
            username=user.username,
            password=hash_password(user.password)
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {"message": "User created successfully", "id": new_user.id}

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="User already exists")

    except OperationalError:
        db.rollback()
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    try:
        existing_user = db.query(User).filter(User.username == user.username).first()
        if not existing_user:
            raise HTTPException(status_code=401, detail="Invalid username or password")

        if not verify_password(user.password, existing_user.password):
            raise HTTPException(status_code=401, detail="Invalid username or password")

        return {"message": "Login successful"}

    except OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return {"id": user.id, "username": user.username}

    except OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/users/{user_id}")
def update_user_put(user_id: int, payload: UserUpdatePut, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.username = payload.username
        user.password = hash_password(payload.password)

        db.commit()
        db.refresh(user)
        return {"message": "User updated", "id": user.id, "username": user.username}

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists")

    except OperationalError:
        db.rollback()
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.patch("/users/{user_id}")
def update_user_patch(user_id: int, payload: UserUpdatePatch, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if payload.username is not None:
            user.username = payload.username
        if payload.password is not None:
            user.password = hash_password(payload.password)

        db.commit()
        db.refresh(user)
        return {"message": "User updated", "id": user.id, "username": user.username}

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists")

    except OperationalError:
        db.rollback()
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()
        return Response(status_code=204)

    except OperationalError:
        db.rollback()
        raise HTTPException(status_code=503, detail="Database unavailable")

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
