from pydantic import BaseModel, field_validator
from typing import Optional
import datetime


current_year = datetime.datetime.now().year


class AuthorBase(BaseModel):
    full_name: str
    birth_year: Optional[int] = None

    @field_validator("full_name")
    @classmethod
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError("نام نویسنده نمی‌تواند خالی باشد")
        return v.strip()

    @field_validator("birth_year")
    @classmethod
    def valid_birth_year(cls, v):
        if v is not None and (v < 1000 or v > current_year):
            raise ValueError("سال تولد معتبر نیست")
        return v


class AuthorCreate(AuthorBase):
    pass


class AuthorUpdate(AuthorBase):
    full_name: Optional[str] = None


class AuthorResponse(AuthorBase):
    id: int

    model_config = {"from_attributes": True}


class CategoryBase(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("عنوان دسته‌بندی نمی‌تواند خالی باشد")
        return v.strip()


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(CategoryBase):
    title: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: int

    model_config = {"from_attributes": True}


class BookBase(BaseModel):
    title: str
    description: Optional[str] = None
    publish_year: Optional[int] = None
    pages: Optional[int] = None
    author_id: int
    category_id: int

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("عنوان کتاب نمی‌تواند خالی باشد")
        return v.strip()

    @field_validator("pages")
    @classmethod
    def pages_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("تعداد صفحات باید بیشتر از صفر باشد")
        return v

    @field_validator("publish_year")
    @classmethod
    def valid_publish_year(cls, v):
        if v is not None and (v < 1000 or v > current_year):
            raise ValueError("سال انتشار معتبر نیست")
        return v


class BookCreate(BookBase):
    pass


class BookUpdate(BookBase):
    title: Optional[str] = None
    author_id: Optional[int] = None
    category_id: Optional[int] = None


class BookResponse(BookBase):
    id: int

    model_config = {"from_attributes": True}
