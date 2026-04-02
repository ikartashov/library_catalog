from typing import Generic, TypeVar, Type
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from library_catalog.data.models.book import Book

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    async def create(self, **kwargs) -> T:
        result = self.model(**kwargs)
        self.session.add(result)
        await self.session.flush()
        await self.session.refresh(result)
        return result

    async def get_by_id(self, id: UUID) -> T | None:
        result = await self.session.get(self.model, id)
        return result

    async def update(self, obj: T, **kwargs) -> T | None:
        """Принимает уже загруженный объект вместо повторного SELECT."""
        for key, value in kwargs.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        await self.session.flush()
        await self.session.refresh(obj)
        return obj

    async def delete(self, id: UUID) -> bool:
        result = await self.session.get(self.model, id)
        if not result:
            return False
        await self.session.delete(result)
        await self.session.flush()
        return True

    async def get_all(
            self,
            limit: int = 100,
            offset: int = 0,
    ) -> list[T]:
        stmt = select(self.model).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class BookRepository(BaseRepository[Book]):

    def __init__(self, session: AsyncSession):
        super().__init__(session, Book)

    def _build_filter_conditions(
            self,
            title: str | None,
            author: str | None,
            genre: str | None,
            year: int | None,
            available: bool | None,
    ) -> list:
        conditions = []
        if title:
            conditions.append(Book.title.ilike(f"%{title}%"))
        if author:
            conditions.append(Book.author.ilike(f"%{author}%"))
        if genre:
            conditions.append(Book.genre == genre)
        if year:
            conditions.append(Book.year == year)
        if available is not None:
            conditions.append(Book.available == available)
        return conditions

    async def find_by_filters(
            self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> list[Book]:
        conditions = self._build_filter_conditions(title, author, genre, year, available)
        stmt = select(Book).where(*conditions).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def find_with_count(
            self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,
            limit: int = 20,
            offset: int = 0,
    ) -> tuple[list[Book], int]:
        conditions = self._build_filter_conditions(title, author, genre, year, available)

        stmt = (
            select(Book, func.count().over().label("total"))
            .where(*conditions)
            .limit(limit)
            .offset(offset)
        )

        result = await self.session.execute(stmt)
        rows = result.all()

        if not rows:
            return [], 0

        books = [book for book, _ in rows]
        total = rows[0].total

        return books, total

    async def find_by_isbn(self, isbn: str) -> Book | None:
        stmt = select(Book).where(Book.isbn == isbn)
        result = await self.session.execute(stmt)
        book = result.scalars().first()
        return book

    async def count_by_filters(
            self,
            title: str | None = None,
            author: str | None = None,
            genre: str | None = None,
            year: int | None = None,
            available: bool | None = None,
    ) -> int:
        conditions = self._build_filter_conditions(title, author, genre, year, available)
        stmt = select(func.count()).select_from(Book).where(*conditions)
        result = await self.session.execute(stmt)
        return result.scalar() or 0
