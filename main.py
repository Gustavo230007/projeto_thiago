from fastapi import FastAPI, APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from passlib.context import CryptContext
import sqlite3

app = FastAPI()

DATABASE = "test.db"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------------------------
# BANCO DE DADOS (SQL PURO)
# -------------------------

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def criar_tabelas():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# Cria a tabela ao iniciar a aplicação
criar_tabelas()

# -------------------------
# SCHEMAS
# -------------------------

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class OrderUpdate(BaseModel):
    item: Optional[str] = None
    quantidade: Optional[int] = None

# -------------------------
# ROTAS DE AUTENTICAÇÃO
# -------------------------

auth_router = APIRouter(prefix="/auth", tags=["auth"])

@auth_router.post("/criar_conta")
async def criar_usuario(user_data: UserCreate):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        (user_data.email,)
    )
    usuario_existente = cursor.fetchone()

    if usuario_existente:
        conn.close()
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    hashed_password = pwd_context.hash(user_data.password)

    cursor.execute(
        "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
        (user_data.name, user_data.email, hashed_password)
    )

    conn.commit()
    conn.close()

    return {"mensagem": "Usuário criado com sucesso!"}

# -------------------------
# ROTAS DE PEDIDOS
# -------------------------

order_router = APIRouter(prefix="/order", tags=["order"])

@order_router.get("/")
async def listar_pedidos():
    return {"mensagem": "Lista de pedidos acessada"}

@order_router.put("/{order_id}")
async def atualizar_pedido(order_id: int, order: OrderUpdate):
    return {
        "mensagem": f"Pedido {order_id} atualizado",
        "dados": order
    }

@order_router.delete("/{order_id}")
async def deletar_pedido(order_id: int):
    return {"mensagem": f"Pedido {order_id} deletado com sucesso"}

# -------------------------
# REGISTRO DAS ROTAS
# -------------------------

app.include_router(auth_router)
app.include_router(order_router)

@app.get("/")
async def home():
    return {"status": "API online e unificada"}
