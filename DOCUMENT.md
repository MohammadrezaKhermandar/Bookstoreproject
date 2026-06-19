# مستند پروژه Bookstore API

---

## فهرست مطالب

1. [معرفی پروژه](#معرفی-پروژه)
2. [چرا FastAPI؟](#چرا-fastapi)
3. [ساختار پروژه](#ساختار-پروژه)
4. [آموزش FastAPI از صفر](#آموزش-fastapi-از-صفر)
   - [مفاهیم پایه](#مفاهیم-پایه)
   - [تعریف Route](#تعریف-route)
   - [Path Parameter و Query Parameter](#path-parameter-و-query-parameter)
   - [Request Body](#request-body)
   - [Response Model](#response-model)
   - [Status Code](#status-code)
   - [Dependency Injection](#dependency-injection)
   - [Router و تفکیک کدها](#router-و-تفکیک-کدها)
5. [کار با دیتابیس (SQLAlchemy)](#کار-با-دیتابیس-sqlalchemy)
6. [اعتبارسنجی با Pydantic](#اعتبارسنجی-با-pydantic)
7. [مدیریت خطاها](#مدیریت-خطاها)
8. [مستندات Swagger](#مستندات-swagger)
9. [نکات مهم و دام‌های رایج](#نکات-مهم-و-دامهای-رایج)
10. [توضیحات بیزینسی پروژه](#توضیحات-بیزینسی-پروژه)

---

## معرفی پروژه

این پروژه یک REST API برای مدیریت کتابخانه است. سه موجودیت اصلی داریم: **نویسنده**، **دسته‌بندی** و **کتاب**. هر کتاب به یک نویسنده و یک دسته‌بندی وصله.

تکنولوژی‌های استفاده شده:
- **FastAPI** — فریمورک اصلی
- **SQLAlchemy** — ORM برای کار با دیتابیس
- **SQLite** — دیتابیس (برای توسعه و تست)
- **Pydantic** — اعتبارسنجی داده‌ها

---

## چرا FastAPI؟

FastAPI یکی از سریع‌ترین فریمورک‌های پایتون برای ساخت APIه. چند مزیت اصلیش:

**سرعت بالا** — از نظر پرفورمنس در کنار NodeJS و Go قرار می‌گیره. دلیلش استفاده از `asyncio` و `Starlette` زیر کاپوته.

**تایپ هینت پایتون** — FastAPI از type hint های پایتون استفاده می‌کنه و ازشون برای اعتبارسنجی خودکار، مستندسازی خودکار و تکمیل خودکار در IDE کمک می‌گیره. یعنی یه بار کد می‌نویسی، خیلی کارها خودش انجام می‌شه.

**Swagger خودکار** — بدون اینکه چیزی بنویسی، مستندات تعاملی برات می‌سازه.

**اعتبارسنجی خودکار** — با Pydantic ادغام شده و داده‌های ورودی رو قبل از رسیدن به کدت چک می‌کنه.

---

## ساختار پروژه

```
Bookstore/
├── main.py          ← نقطه ورود برنامه
├── database.py      ← تنظیمات اتصال به دیتابیس
├── models.py        ← مدل‌های SQLAlchemy (ساختار جداول)
├── schemas.py       ← مدل‌های Pydantic (اعتبارسنجی و سریالایز)
├── requirements.txt ← کتابخانه‌های مورد نیاز
└── routers/
    ├── __init__.py
    ├── authors.py   ← اندپوینت‌های نویسنده‌ها
    ├── categories.py← اندپوینت‌های دسته‌بندی‌ها
    └── books.py     ← اندپوینت‌های کتاب‌ها
```

این ساختار رو بهش می‌گن **تفکیک مسئولیت‌ها (Separation of Concerns)**. هر فایل یه کار مشخص داره و دنبال هم نمی‌ریم همه چیز رو توی یه فایل بنویسیم.

---

## آموزش FastAPI از صفر

### مفاهیم پایه

یه FastAPI ساده اینه:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def hello():
    return {"message": "سلام"}
```

همین. سه خط کد و یه API دارید که روی `http://localhost:8000` جواب می‌ده.

برای اجرا:
```bash
uvicorn main:app --reload
```

- `main` اسم فایله (main.py)
- `app` اسم شیء FastAPI که ساختیم
- `--reload` یعنی با هر تغییری سرور ری‌استارت بشه (فقط برای توسعه)

---

### تعریف Route

Route یعنی چه آدرسی به چه تابعی وصل بشه. توی FastAPI با decorator تعریف می‌شه:

```python
@app.get("/books")       # GET /books
@app.post("/books")      # POST /books
@app.put("/books/{id}")  # PUT /books/1
@app.delete("/books/{id}") # DELETE /books/1
```

هر HTTP method یه decorator جداگانه داره. این با یه استاندارد بهش می‌گن **RESTful API**.

| Method | کاربرد |
|--------|---------|
| GET | دریافت اطلاعات |
| POST | ایجاد رکورد جدید |
| PUT | به‌روزرسانی کامل رکورد |
| PATCH | به‌روزرسانی جزئی رکورد |
| DELETE | حذف رکورد |

---

### Path Parameter و Query Parameter

**Path Parameter** — بخشی از آدرس URL:

```python
@app.get("/books/{book_id}")
def get_book(book_id: int):
    return {"id": book_id}
```

اگه بزنی `GET /books/5`، مقدار `book_id` برابر `5` می‌شه. FastAPI خودش `int` هم می‌کنه و اگه یه چیز غیر عددی بفرستی خطا می‌ده.

**Query Parameter** — بعد از `?` در URL:

```python
@app.get("/books/search")
def search(title: str, page: int = 1):
    return {"title": title, "page": page}
```

آدرس: `GET /books/search?title=clean&page=2`

اگه مقدار default داشته باشه (مثل `page: int = 1`) اختیاریه. اگه نداشته باشه اجباریه.

**نکته مهم:** توی پروژه ما اندپوینت‌های `/books/search` و `/books/filter` قبل از `/books/{book_id}` تعریف شدن. دلیلش اینه که FastAPI روت‌ها رو به ترتیب چک می‌کنه. اگه `/{book_id}` اول بود، وقتی می‌زدی `/books/search`، کلمه `search` رو به عنوان `book_id` می‌گرفت و خطا می‌داد.

```python
# ترتیب درست:
@router.get("/search")   # اول
@router.get("/filter")   # بعد
@router.get("/{book_id}") # آخر
```

---

### Request Body

وقتی می‌خوای داده بفرستی (مثلاً POST)، داده رو توی body درخواست می‌ذاری. FastAPI با Pydantic این رو مدیریت می‌کنه:

```python
from pydantic import BaseModel

class BookCreate(BaseModel):
    title: str
    pages: int

@app.post("/books")
def create_book(book: BookCreate):
    # book.title و book.pages در دسترسن
    return book
```

FastAPI خودش JSON رو می‌گیره، parse می‌کنه، اعتبارسنجی می‌کنه و به صورت شیء `BookCreate` در اختیارت می‌ذاره. اگه داده معتبر نباشه، قبل از اینکه تابعت اجرا بشه خطا برمی‌گردونه.

---

### Response Model

می‌تونی مشخص کنی جواب API چه شکلی باشه:

```python
@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int):
    # ...
```

این کار چند فایده داره:
- FastAPI داده‌های اضافه رو فیلتر می‌کنه (مثلاً اگه پسورد توی دیتابیسته ولی توی `BookResponse` نیست، برنمی‌گرده)
- توی Swagger مشخصه جواب چه فرمتیه
- اگه کدت یه چیز اشتباه برگردونه، خطا می‌ده

---

### Status Code

به صورت پیش‌فرض FastAPI کد `200` برمی‌گردونه. می‌تونی تغییرش بدی:

```python
@app.post("/books", status_code=201)  # Created
def create_book(...):
    ...

@app.delete("/books/{id}", status_code=204)  # No Content
def delete_book(...):
    ...
```

کدهای رایج:
- `200` — موفق
- `201` — ایجاد شد
- `204` — موفق، محتوایی برای برگشت نیست
- `400` — درخواست اشتباه
- `404` — پیدا نشد
- `422` — داده‌های ورودی معتبر نیستن (FastAPI خودش این رو مدیریت می‌کنه)
- `500` — خطای سرور

---

### Dependency Injection

یکی از قوی‌ترین فیچرهای FastAPI اینه. وقتی یه چیز مشترک داری که توی خیلی از توابع لازمه، می‌تونی اون رو به عنوان dependency تعریف کنی:

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from database import get_db

@app.get("/books")
def get_books(db: Session = Depends(get_db)):
    return db.query(Book).all()
```

`get_db` یه تابعه که session دیتابیس می‌سازه و بعد از پایان درخواست می‌بندتش. FastAPI خودش این چرخه رو مدیریت می‌کنه.

```python
# database.py
def get_db():
    db = SessionLocal()
    try:
        yield db      # session رو تحویل می‌ده
    finally:
        db.close()    # بعد از پایان درخواست بسته می‌شه
```

`yield` اینجا خیلی مهمه — یعنی بعد از اتمام تابع route، کد بعد از yield اجرا می‌شه. این pattern برای منابعی که باید حتماً بسته بشن (مثل اتصال دیتابیس) خیلی مفیده.

---

### Router و تفکیک کدها

اگه همه route ها رو توی `main.py` بنویسی، فایلت خیلی بزرگ و بی‌نظم می‌شه. FastAPI یه راه‌حل داره به اسم `APIRouter`:

```python
# routers/books.py
from fastapi import APIRouter

router = APIRouter(prefix="/books", tags=["Books"])

@router.get("/")
def get_books():
    ...
```

بعد توی main.py:

```python
from routers import books

app.include_router(books.router)
```

- `prefix="/books"` یعنی تمام route های این فایل با `/books` شروع می‌شن
- `tags=["Books"]` برای دسته‌بندی توی Swagger

---

## کار با دیتابیس (SQLAlchemy)

### تعریف مدل

مدل‌های SQLAlchemy ساختار جداول دیتابیس رو تعریف می‌کنن:

```python
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author_id = Column(Integer, ForeignKey("authors.id"))

    author = relationship("Author", back_populates="books")
```

- `__tablename__` اسم جدول توی دیتابیسه
- `primary_key=True` این ستون کلید اصلیه
- `index=True` روی این ستون index می‌ذاره (جستجو رو سریع‌تر می‌کنه)
- `nullable=False` مقدار اجباریه
- `ForeignKey` ارتباط با جدول دیگه

### ارتباط بین جداول (Relationship)

توی این پروژه ارتباط‌ها این‌طوریه:

```
Author (1) ──── (N) Book
Category (1) ──── (N) Book
```

یعنی یک نویسنده می‌تونه چند کتاب داشته باشه (one-to-many).

```python
# داخل Author:
books = relationship("Book", back_populates="author")

# داخل Book:
author = relationship("Author", back_populates="books")
```

`back_populates` یعنی از هر دو طرف می‌تونی به رابطه دسترسی داشته باشی:
- `author.books` — لیست کتاب‌های نویسنده
- `book.author` — نویسنده کتاب

### عملیات پایه روی دیتابیس

```python
# خواندن همه
db.query(Book).all()

# خواندن با فیلتر
db.query(Book).filter(Book.id == book_id).first()

# جستجوی متنی (case-insensitive)
db.query(Book).filter(Book.title.ilike(f"%{title}%")).all()

# ایجاد
new_book = Book(title="...", author_id=1)
db.add(new_book)
db.commit()
db.refresh(new_book)  # ID جدید رو از دیتابیس می‌خونه

# ویرایش
book.title = "عنوان جدید"
db.commit()

# حذف
db.delete(book)
db.commit()
```

**نکته درباره `db.refresh()`:** بعد از commit، شیء پایتون ممکنه با دیتابیس sync نباشه (مثلاً ID که دیتابیس تولید کرده). `refresh` داده‌های به‌روز رو از دیتابیس می‌کشه.

---

## اعتبارسنجی با Pydantic

### تفاوت Schema و Model

یه اشتباه رایج اینه که مدل SQLAlchemy و Schema Pydantic رو با هم قاطی کنیم. اینا دو چیز جدان:

- **Model (SQLAlchemy)** — ساختار جدول دیتابیس
- **Schema (Pydantic)** — ساختار داده‌هایی که از API می‌گیریم یا می‌فرستیم

معمولاً برای هر موجودیت چند schema داریم:

```python
class BookBase(BaseModel):     # فیلدهای مشترک
    title: str
    pages: int

class BookCreate(BookBase):    # برای POST — همه فیلدها اجباری
    pass

class BookUpdate(BookBase):    # برای PUT — فیلدها اختیاری
    title: Optional[str] = None
    pages: Optional[int] = None

class BookResponse(BookBase):  # برای جواب API
    id: int
    model_config = {"from_attributes": True}
```

`from_attributes = True` لازمه که Pydantic بتونه از یه شیء SQLAlchemy بخونه (به جای dict).

### اعتبارسنجی سفارشی

با `field_validator` می‌تونی منطق اعتبارسنجی خودت رو بنویسی:

```python
from pydantic import field_validator

class BookCreate(BaseModel):
    title: str
    pages: int
    publish_year: int

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError("عنوان نمی‌تواند خالی باشد")
        return v.strip()  # می‌تونی مقدار رو transform کنی

    @field_validator("pages")
    @classmethod
    def pages_positive(cls, v):
        if v <= 0:
            raise ValueError("تعداد صفحات باید بیشتر از صفر باشد")
        return v
```

اگه اعتبارسنجی fail بشه، FastAPI خودکار خطای `422 Unprocessable Entity` با جزئیات خطا برمی‌گردونه.

---

## مدیریت خطاها

### HTTPException

برای برگردوندن خطاهای HTTP از `HTTPException` استفاده می‌کنیم:

```python
from fastapi import HTTPException

@app.get("/books/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="کتاب پیدا نشد")
    return book
```

جواب خطا یه JSON هست:
```json
{
  "detail": "کتاب پیدا نشد"
}
```

### خطاهای اعتبارسنجی

FastAPI خودش خطاهای Pydantic رو handle می‌کنه و به این شکل برمی‌گردونه:

```json
{
  "detail": [
    {
      "loc": ["body", "pages"],
      "msg": "تعداد صفحات باید بیشتر از صفر باشد",
      "type": "value_error"
    }
  ]
}
```

### نکته‌ای درباره حذف

توی این پروژه قبل از حذف نویسنده یا دسته‌بندی، چک می‌کنیم کتابی بهشون وصل نباشه:

```python
if author.books:
    raise HTTPException(
        status_code=400,
        detail="نویسنده دارای کتاب است و نمی‌توان حذف کرد"
    )
```

این یه تصمیم بیزینسی‌ه. می‌تونستیم به جاش cascade delete تعریف کنیم (حذف نویسنده = حذف همه کتاب‌هاش)، ولی اینجا محافظه‌کارانه‌تر رفتیم.

---

## مستندات Swagger

FastAPI به صورت خودکار دو مستند تولید می‌کنه:

- `http://localhost:8000/docs` — Swagger UI (تعاملی، می‌تونی تست کنی)
- `http://localhost:8000/redoc` — ReDoc (خواناتر، برای مستندسازی)

برای غنی‌تر کردن مستندات، می‌تونی توضیحات اضافه کنی:

```python
app = FastAPI(
    title="Bookstore API",
    description="API برای مدیریت کتاب‌ها",
    version="1.0.0",
)

@router.get(
    "/",
    response_model=list[BookResponse],
    summary="لیست کتاب‌ها",
    description="تمام کتاب‌های موجود را برمی‌گرداند.",
)
def get_books(...):
    ...
```

- `summary` — عنوان کوتاه (توی لیست اندپوینت‌ها نشون داده می‌شه)
- `description` — توضیح کامل‌تر

---

## نکات مهم و دام‌های رایج

### ۱. ترتیب Route ها مهمه

```python
# اشتباه — search هیچ‌وقت اجرا نمی‌شه
@router.get("/{book_id}")
@router.get("/search")

# درست
@router.get("/search")
@router.get("/{book_id}")
```

### ۲. `db.refresh()` رو فراموش نکن

```python
db.add(new_book)
db.commit()
db.refresh(new_book)  # بدون این، new_book.id ممکنه None باشه
return new_book
```

### ۳. `exclude_unset=True` برای PUT

```python
update_data = data.model_dump(exclude_unset=True)
```

این می‌گه فقط فیلدهایی که کاربر فرستاده رو در نظر بگیر. بدون این، فیلدهایی که نفرستاده با `None` جایگزین می‌شن.

### ۴. Session دیتابیس رو مستقیم نبند

```python
# اشتباه
db = SessionLocal()
result = db.query(Book).all()
db.close()
return result

# درست — از Depends استفاده کن
def get_books(db: Session = Depends(get_db)):
    return db.query(Book).all()
```

با `Depends` مطمئنی که حتی اگه خطا بیاد هم session بسته می‌شه.

### ۵. تفاوت `first()` و `all()`

```python
db.query(Book).filter(Book.id == 1).first()  # یه نتیجه یا None
db.query(Book).all()                          # لیست (ممکنه خالی باشه)
```

### ۶. مدل SQLAlchemy رو مستقیم return نکن بدون response_model

FastAPI نمی‌دونه چطور یه شیء SQLAlchemy رو به JSON تبدیل کنه مگه اینکه `response_model` تعریف کرده باشی و `from_attributes = True` گذاشته باشی.

### ۷. ایجاد جداول

```python
Base.metadata.create_all(bind=engine)
```

این خط جداول رو اگه وجود نداشتن می‌سازه. باید قبل از شروع برنامه اجرا بشه، به همین خاطر توی `main.py` اول از همه گذاشتیم.

---

## چطور یه سرویس جدید اضافه کنیم؟

فرض کن می‌خوای موجودیت `Publisher` (ناشر) اضافه کنی. مراحل:

**مرحله ۱ — مدل دیتابیس** (models.py):
```python
class Publisher(Base):
    __tablename__ = "publishers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    country = Column(String)
    books = relationship("Book", back_populates="publisher")
```

**مرحله ۲ — Schema** (schemas.py):
```python
class PublisherBase(BaseModel):
    name: str
    country: Optional[str] = None

class PublisherCreate(PublisherBase):
    pass

class PublisherResponse(PublisherBase):
    id: int
    model_config = {"from_attributes": True}
```

**مرحله ۳ — Router** (routers/publishers.py):
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas

router = APIRouter(prefix="/publishers", tags=["Publishers"])

@router.get("/", response_model=list[schemas.PublisherResponse])
def get_publishers(db: Session = Depends(get_db)):
    return db.query(models.Publisher).all()

# ... بقیه CRUD
```

**مرحله ۴ — ثبت در main.py**:
```python
from routers import publishers
app.include_router(publishers.router)
```

همین. این pattern رو برای هر موجودیت جدید تکرار کن.

---

## توضیحات بیزینسی پروژه

### هدف سیستم

این API یه backend برای یه کتابفروشی یا کتابخانه آنلاینه. با این API می‌شه:
- کاتالوگ کتاب‌ها رو مدیریت کرد
- کتاب‌ها رو بر اساس نویسنده یا دسته‌بندی فیلتر کرد
- جستجو در عنوان کتاب‌ها

### موجودیت‌ها و رابطه‌هاشون

```
Author ←──── Book ────→ Category
```

- هر کتاب دقیقاً یه نویسنده و یه دسته‌بندی داره
- یه نویسنده می‌تونه چند کتاب داشته باشه
- یه دسته‌بندی می‌تونه چند کتاب داشته باشه

### قوانین بیزینسی

- نویسنده یا دسته‌بندی‌ای که کتاب داره حذف نمی‌شه (حفظ یکپارچگی داده)
- ثبت کتاب بدون نویسنده یا دسته‌بندی معتبر ممکن نیست
- جستجوی کتاب case-insensitive‌ه (حروف بزرگ و کوچک فرقی نمی‌کنه)

### امکانات قابل توسعه

اگه بخوای این پروژه رو بزرگ‌تر کنی، چند چیزیه که می‌تونی اضافه کنی:

- **احراز هویت** — با JWT و OAuth2 که FastAPI پشتیبانی می‌کنه
- **Pagination** — برای لیست‌های بزرگ (`skip` و `limit`)
- **آپلود تصویر** — عکس جلد کتاب
- **امتیازدهی** — کاربرها بتونن به کتاب‌ها امتیاز بدن
- **PostgreSQL** — برای محیط production به جای SQLite
- **Migration** — با Alembic برای مدیریت تغییرات دیتابیس

### نکته‌ای درباره محیط Production

SQLite برای توسعه و تست خوبه ولی برای production نه. دلیلش اینه که SQLite همزمانی بالا رو خوب handle نمی‌کنه. برای production از PostgreSQL یا MySQL استفاده کن. فقط کافیه `SQLALCHEMY_DATABASE_URL` رو عوض کنی:

```python
# توسعه
SQLALCHEMY_DATABASE_URL = "sqlite:///./bookstore.db"

# Production
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/bookstore"
```

بقیه کد دست نمی‌خوره. این یکی از مزایای استفاده از ORM‌ه.

---

*آخرین به‌روزرسانی: خرداد ۱۴۰۵*
