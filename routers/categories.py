from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "/",
    response_model=list[schemas.CategoryResponse],
    summary="لیست دسته‌بندی‌ها",
    description="تمام دسته‌بندی‌های موجود را برمی‌گرداند.",
)
def get_categories(db: Session = Depends(get_db)):
    return db.query(models.Category).all()


@router.get(
    "/{category_id}",
    response_model=schemas.CategoryResponse,
    summary="اطلاعات یک دسته‌بندی",
    description="اطلاعات یک دسته‌بندی خاص را بر اساس ID برمی‌گرداند.",
)
def get_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")
    return category


@router.post(
    "/",
    response_model=schemas.CategoryResponse,
    status_code=201,
    summary="ایجاد دسته‌بندی",
    description="یک دسته‌بندی جدید ایجاد می‌کند.",
)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    new_category = models.Category(**category.model_dump())
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


@router.put(
    "/{category_id}",
    response_model=schemas.CategoryResponse,
    summary="ویرایش دسته‌بندی",
    description="اطلاعات یک دسته‌بندی موجود را به‌روزرسانی می‌کند.",
)
def update_category(category_id: int, data: schemas.CategoryUpdate, db: Session = Depends(get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(category, key, value)

    db.commit()
    db.refresh(category)
    return category


@router.delete(
    "/{category_id}",
    status_code=204,
    summary="حذف دسته‌بندی",
    description="یک دسته‌بندی را حذف می‌کند. در صورتی که دسته‌بندی کتاب داشته باشد، حذف امکان‌پذیر نیست.",
)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")
    if category.books:
        raise HTTPException(status_code=400, detail="دسته‌بندی دارای کتاب است و نمی‌توان حذف کرد")
    db.delete(category)
    db.commit()


@router.get(
    "/{category_id}/books",
    response_model=list[schemas.BookResponse],
    summary="کتاب‌های یک دسته‌بندی",
    description="تمام کتاب‌های یک دسته‌بندی خاص را برمی‌گرداند.",
)
def get_category_books(category_id: int, db: Session = Depends(get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="دسته‌بندی پیدا نشد")
    return category.books
