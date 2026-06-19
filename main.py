from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import authors, categories, books

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Bookstore API",
    description="API برای مدیریت کتاب‌ها، نویسنده‌ها و دسته‌بندی‌ها",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(authors.router)
app.include_router(categories.router)
app.include_router(books.router)
