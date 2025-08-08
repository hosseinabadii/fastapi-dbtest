import os

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_session():
    with SessionLocal() as db:
        yield db


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]


Base.metadata.create_all(bind=engine)


class UserCreate(BaseModel):
    name: str
    email: str


class UserPublic(BaseModel):
    id: int
    name: str
    email: str


app = FastAPI(
    title="Simple User API",
    description="A simple API to create and retrieve users from a PostgreSQL database.",
    version="1.0.0",
)


@app.post("/users/", response_model=UserPublic, status_code=201)
def create_user(user: UserCreate, session: Session = Depends(get_session)):
    db_user = User(name=user.name, email=user.email)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.get("/users/", response_model=list[UserPublic])
def read_users(skip: int = 0, limit: int = 10, session: Session = Depends(get_session)):
    users = session.execute(select(User).offset(skip).limit(limit)).scalars().all()
    return users
