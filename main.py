from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import Optional
from passlib.context import CryptContext


SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)


Base.metadata.create_all(bind=engine)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class OrderUpdate(BaseModel):
    item: Optional[str] = None
    quantidade: Optional[int] = None


app = FastAPI()

auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/criar_conta")
async def criar_usuario(user_data: UserCreate, db: Session = Depends(get_db)):
    usuario_existente = db.query(User).filter(User.email == user_data.email).first()
    if usuario_existente:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    hashed_password = pwd_context.hash(user_data.password)
    novo_usuario = User(name=user_data.name, email=user_data.email, password=hashed_password)
    
    db.add(novo_usuario)
    db.commit()
    return {"mensagem": "Usuário criado com sucesso!"}


order_router = APIRouter(prefix="/order", tags=["order"])

@order_router.get("/")
async def listar_pedidos():
    return {"mensagem": "Lista de pedidos acessada"}

@order_router.put("/{order_id}")
async def atualizar_pedido(order_id: int, order: OrderUpdate):
    return {"mensagem": f"Pedido {order_id} atualizado", "dados": order}

@order_router.delete("/{order_id}")
async def deletar_pedido(order_id: int):
    return {"mensagem": f"Pedido {order_id} deletado com sucesso"}


app.include_router(auth_router)
app.include_router(order_router)

@app.get("/")
async def home():
    return {"status": "API online e unificada"}