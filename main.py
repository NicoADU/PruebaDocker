#Dependencia para instalar
#pip install fastapi uvicorn sqlalchemy


# Imports necesarios

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from datetime import datetime

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker


# a. configuracion de Base de Datos (SQLite)
# Se crea la conexión a SQLite
DATABASE_URL = "sqlite:///./items.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Sesión para interactuar con la DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos ORM
Base = declarative_base()



# a. DEFINICIÓN DE LA TABLA "items"
# Columnas: id, name, price, created_at
class ItemDB(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


# Crear la tabla en la base de datos
Base.metadata.create_all(bind=engine)


# c. Modelos Pydantic (VALIDACIÓN)
# Cada endpoint tiene su propio modelo BaseModel

# Modelo para entrada (POST)
class ItemCreate(BaseModel):
    name: str
    price: float


# Modelo para salida (GET)
class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    created_at: datetime

    class Config:
        from_attributes = True  # permite convertir desde ORM


# CREACIÓN DE LA APP
app = FastAPI()


# b. ENDPOINT POST
# Permite agregar UNA O MÁS filas
@app.post("/items", response_model=List[ItemResponse])
def create_items(items: List[ItemCreate]):
    db = SessionLocal()

    # Lista donde guardaremos los objetos creados
    db_items = []

    for item in items:
        # Crear instancia del modelo DB
        db_item = ItemDB(
            name=item.name,
            price=item.price
        )
        db.add(db_item)
        db_items.append(db_item)

    # Guardar en la base de datos
    db.commit()

    # Refrescar para obtener IDs generados
    for db_item in db_items:
        db.refresh(db_item)

    db.close()

    return db_items


# c. ENDPOINT GET
# Permite leer los datos de la tabla
@app.get("/items", response_model=List[ItemResponse])
def get_items():
    db = SessionLocal()

    # Consultar todos los registros
    items = db.query(ItemDB).all()

    db.close()

    return items