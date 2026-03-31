from datetime import datetime, timezone
import uuid
from src.library_catalog.core.database import Base
from sqlalchemy import String, Boolean, Text, JSON, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID


class Book(Base):
    """
    Модель книги для библиотечного каталога.

    Содержит основную информацию о книге: название, автора, год выпуска,
    жанр, количество страниц, статус доступности и дополнительные данные.
    """
    __tablename__ = 'books'
    __table_args__ = {'extend_existing': True}

    book_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        index=True,
    )
    author: Mapped[str] = mapped_column(
        String(300),
        nullable=False,
        index=True,
    )
    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
    )
    genre: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    pages: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True,
    )
    isbn: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
        unique=True
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )
    extra: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def __repr__(self) -> str:
        return f'<Book(id={self.book_id}, title={self.title})>'
