from typing import Any

from ..base.base_client import BaseApiClient
from ...domain.exceptions import OpenLibraryException
from .schemas import OpenLibrarySearchResponse, OpenLibrarySearchDoc


class OpenLibraryClient(BaseApiClient):
    """Клиент для Open Library API."""

    def __init__(
        self,
        base_url: str = "https://openlibrary.org",
        timeout: float = 10.0,
    ):
        super().__init__(base_url, timeout=timeout)

    def client_name(self) -> str:
        return "openlibrary"

    def _extract_book_data(self, doc: OpenLibrarySearchDoc) -> dict[str, Any]:
        """
        Извлечь нужные поля из ответа Open Library.

        Args:
            doc: Документ из массива docs

        Returns:
            dict: Обработанные данные
        """
        result: dict[str, Any] = {}

        if doc.cover_i:
            result["cover_url"] = self._get_cover_url(doc.cover_i)

        if doc.subject:
            result["subjects"] = doc.subject[:10]

        if doc.publisher:
            result["publisher"] = doc.publisher[0]

        if doc.language:
            result["language"] = doc.language[0]

        if doc.ratings_average:
            result["ratings"] = doc.ratings_average

        return result

    def _get_cover_url(self, cover_id: int | None) -> str | None:
        """Получить URL обложки."""
        if not cover_id:
            return None
        return f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"

    async def search_by_isbn(self, isbn: str) -> dict | None:
        """Поиск по ISBN с валидацией схемы."""
        try:
            data = await self._get("/search.json", params={"isbn": isbn, "limit": 1})

            response_data = OpenLibrarySearchResponse.model_validate(data)

            if not response_data.docs:
                return None

            return self._extract_book_data(response_data.docs[0])
        except OpenLibraryException:
            return None

    async def search_by_title_author(self, title: str, author: str) -> dict | None:
        """Поиск по title+author с валидацией схемы."""
        try:
            data = await self._get(
                "/search.json", params={"title": title, "author": author, "limit": 1}
            )

            # ✅ ВАЛИДАЦИЯ через Pydantic!
            response_data = OpenLibrarySearchResponse.model_validate(data)

            if not response_data.docs:
                return None

            return self._extract_book_data(response_data.docs[0])
        except OpenLibraryException:
            return None

    async def enrich(
        self,
        title: str,
        author: str,
        isbn: str | None = None,
    ) -> dict[Any, Any]:
        """
        Обогатить данные книги.

        Сначала пытается найти по ISBN, затем по title+author.

        Returns:
            dict[Any, Any]: Обогащенные данные или пустой словарь
        """
        # Попытка 1: По ISBN
        if isbn:
            book = await self.search_by_isbn(isbn)
            if book:
                return book
        # Попытка 2: По title + author
        result = await self.search_by_title_author(title, author)
        return result if result is not None else {}
