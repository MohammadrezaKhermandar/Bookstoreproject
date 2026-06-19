from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
import models
import schemas

router = APIRouter(prefix="/books", tags=["Books"])


@router.get(
    "/search",
    response_model=list[schemas.BookResponse],
    summary="جستجوی کتاب بر اساس عنوان",
    description="کتاب‌هایی که عنوانشان شامل متن جستجو شده باشد را برمی‌گرداند.",
)
def search_books(title: str = Query(..., description="متن جستجو"), db: Session = Depends(get_db)):
    books = db.query(models.Book).filter(models.Book.title.ilike(f"%{title}%")).all()
    return books


@router.get(
    "/filter",
    response_model=list[schemas.BookResponse],
    summary="فیلتر کتاب‌ها",
    description="کتاب‌ها را بر اساس نویسنده یا دسته‌بندی فیلتر می‌کند.",
)
def filter_books(
    author_id: Optional[int] = Query(None, description="ID نویسنده"),
    category_id: Optional[int] = Query(None, description="ID دسته‌بندی"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Book)
    if author_id is not None:
        query = query.filter(models.Book.author_id == author_id)
    if category_id is not None:
        query = query.filter(models.Book.category_id == category_id)
    return query.all()


@router.get(
    "/",
    response_model=list[schemas.BookResponse],
    summary="لیست کتاب‌ها",
    description="تمام کتاب‌های موجود در سیستم را برمی‌گرداند.",
)
def get_books(db: Session = Depends(get_db)):
    return db.query(models.Book).all()


@router.get(
    "/{book_id}",
    response_model=schemas.BookResponse,
    summary="اطلاعات یک کتاب",
    description="اطلاعات یک کتاب خاص را بر اساس ID برمی‌گرداند.",
)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="کتاب پیدا نشد")
    return book


@router.post(
    "/",
    response_model=schemas.BookResponse,
    status_code=201,
    summary="ایجاد کتاب",
    description="یک کتاب جدید ایجاد می‌کند. نویسنده و دسته‌بندی باید از قبل در سیستم ثبت شده باشند.",
)
def create_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    author = db.query(models.Author).filter(models.Author.id == book.author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")

    category = db.query(models.Category).filter(models.Category.id == book.category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")

    new_book = models.Book(**book.model_dump())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book


@router.put(
    "/{book_id}",
    response_model=schemas.BookResponse,
    summary="ویرایش کتاب",
    description="اطلاعات یک کتاب موجود را به‌روزرسانی می‌کند.",
)
def update_book(book_id: int, data: schemas.BookUpdate, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="کتاب پیدا نشد")

    update_data = data.model_dump(exclude_unset=True)

    if "author_id" in update_data:
        author = db.query(models.Author).filter(models.Author.id == update_data["author_id"]).first()
        if not author:
            raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")

    if "category_id" in update_data:
        category = db.query(models.Category).filter(models.Category.id == update_data["category_id"]).first()
        if not category:
            raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")

    for key, value in update_data.items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    return book


@router.delete(
    "/{book_id}",
    status_code=204,
    summary="حذف کتاب",
    description="یک کتاب را از سیستم حذف می‌کند.",
)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="کتاب پیدا نشد")
    db.delete(book)
    db.commit()
