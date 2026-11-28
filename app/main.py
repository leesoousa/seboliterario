from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import models  # Registra os modelos antes de criar as tabelas.
from .database import Base, engine
from .routes import books, customers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="SeboLiterário",
    description="API REST para cadastro de livros usados, clientes e vendas.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Servidor"])
def root():
    return {"message": "SeboLiterário no ar"}


app.include_router(books.router)
app.include_router(customers.router)
