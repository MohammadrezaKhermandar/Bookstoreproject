from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get(
    "/",
    response_model=list[schemas.AuthorResponse],
    summary="لیست نویسنده‌ها",
    description="تمام نویسنده‌های موجود در سیستم را برمی‌گرداند.",
)
def get_authors(db: Session = Depends(get_db)):
    return db.query(models.Author).all()


@router.get(
    "/{author_id}",
    response_model=schemas.AuthorResponse,
    summary="اطلاعات یک نویسنده",
    description="اطلاعات یک نویسنده خاص را بر اساس ID برمی‌گرداند.",
)
def get_author(author_id: int, db: Session = Depends(get_db)):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")
    return author


@router.post(
    "/",
    response_model=schemas.AuthorResponse,
    status_code=201,
    summary="ایجاد نویسنده",
    description="یک نویسنده جدید ایجاد می‌کند.",
)
def create_author(author: schemas.AuthorCreate, db: Session = Depends(get_db)):
    new_author = models.Author(**author.model_dump())
    db.add(new_author)
    db.commit()
    db.refresh(new_author)
    return new_author


@router.put(
    "/{author_id}",
    response_model=schemas.AuthorResponse,
    summary="ویرایش نویسنده",
    description="اطلاعات یک نویسنده موجود را به‌روزرسانی می‌کند.",
)
def update_author(author_id: int, data: schemas.AuthorUpdate, db: Session = Depends(get_db)):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(author, key, value)

    db.commit()
    db.refresh(author)
    return author


@router.delete(
    "/{author_id}",
    status_code=204,
    summary="حذف نویسنده",
    description="یک نویسنده را حذف می‌کند. در صورتی که نویسنده کتاب داشته باشد، حذف امکان‌پذیر نیست.",
)
def delete_author(author_id: int, db: Session = Depends(get_db)):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")
    if author.books:
        raise HTTPException(status_code=400, detail="نویسنده دارای کتاب است و نمی‌توان حذف کرد")
    db.delete(author)
    db.commit()


@router.get(
    "/{author_id}/books",
    response_model=list[schemas.BookResponse],
    summary="کتاب‌های یک نویسنده",
    description="تمام کتاب‌های یک نویسنده خاص را برمی‌گرداند.",
)
def get_author_books(author_id: int, db: Session = Depends(get_db)):
    author = db.query(models.Author).filter(models.Author.id == author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="نویسنده پیدا نشد")
    return author.books
