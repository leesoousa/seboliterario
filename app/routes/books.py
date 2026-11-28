from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Book, Customer
from ..schemas import BookCreate, BookResponse, SaleRequest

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


@router.put("/{book_id}", response_model=BookResponse)
def update_book(book_id: int, data: BookCreate, db: Session = Depends(get_db)):
    book = find_book(book_id, db, lock=True)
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
