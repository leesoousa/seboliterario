from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Book, Customer
from ..schemas import BookCreate, BookResponse, SaleRequest, BookUpdate

router = APIRouter(prefix="/books", tags=["Livros"])


def find_book(book_id: int, db: Session, lock: bool = False) -> Book:
    statement = select(Book).where(Book.id == book_id)
    if lock:
        statement = statement.with_for_update()
    book = db.scalar(statement)
    if book is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado")
    return book


@router.post("", status_code=201, response_model=BookResponse)
def create_book(data: BookCreate, db: Session = Depends(get_db)):
    book = Book(**data.model_dump(), status="available", customer_id=None)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.get("", response_model=list[BookResponse])
def list_books(db: Session = Depends(get_db)):
    return db.scalars(select(Book).order_by(Book.id)).all()


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return find_book(book_id, db)



@router.put("/update", response_model=BookResponse)
def update_book(
    data: BookUpdate,
    db: Session = Depends(get_db)
):

    # Busca o livro pelo título atual
    statement = select(Book).where(
        func.lower(Book.title) == data.current_title.lower()
    )

    books = db.scalars(statement).all()

    # Verifica se o livro existe
    if not books:
        raise HTTPException(
            status_code=404,
            detail="Livro não encontrado"
        )

    # Verifica se existem livros com o mesmo título
    if len(books) > 1:
        raise HTTPException(
            status_code=409,
            detail="Existe mais de um livro com esse título"
        )

    book = books[0]

    # Atualiza os dados do livro
    book.title = data.title
    book.author = data.author
    book.price = data.price

    db.commit()
    db.refresh(book)

    return book



@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = find_book(book_id, db, lock=True)
    db.delete(book)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)



@router.post("/sell", response_model=BookResponse, tags=["Vendas"])
def sell_book(data: SaleRequest, db: Session = Depends(get_db)):

    statement = (
        select(Book)
        .where(func.lower(Book.title) == data.title.lower())
        .order_by(Book.id)
        .with_for_update()
    )

    books = db.scalars(statement).all()

    if not books:
        raise HTTPException(
            status_code=404,
            detail="Livro não encontrado"
        )

    statement_customer = (
        select(Customer)
        .where(
            func.lower(Customer.name) ==
            data.customer_name.lower()
        )
    )

    customers = db.scalars(statement_customer).all()

    if not customers:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

   
    if len(customers) > 1:
        raise HTTPException(
            status_code=409,
            detail="Existe mais de um cliente com esse nome"
        )

    customer = customers[0]

    
    book = next(
        (b for b in books if b.status == "available"),
        None
    )

    if book is None:
        raise HTTPException(
            status_code=409,
            detail="Este livro já foi vendido"
        )

   
    book.status = "sold"
    book.customer_id = customer.id

    db.commit()
    db.refresh(book)

    return book

