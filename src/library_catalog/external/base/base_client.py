from abc import ABC, abstractmethod

import asyncio
import httpx
import logging


class BaseApiClient(ABC):
    """
    Базовый класс для HTTP клиентов внешних API.

    Включает:
    - Retry логику
    - Обработку ошибок
    - Логирование
    - Timeout management
    """

    def __init__(
        self,
        base_url: str,
        timeout: float = 10.0,
        retries: int = 3,
        backoff: float = 0.5,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        self._client = httpx.AsyncClient(timeout=self.timeout)
        self.logger = logging.getLogger(self.client_name())

    @abstractmethod
    def client_name(self) -> str:
        """Имя клиента для логирования."""
        pass

    def _build_url(self, path: str) -> str:
        """Построить полный URL."""
        if not path.startswith("/"):
            path = "/" + path
        return self.base_url + path

    async def _request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        json: dict | None = None,
        headers: dict | None = None,
    ) -> dict:
        """
        Выполнить HTTP запрос с retry логикой.

        Raises:
            httpx.TimeoutException: При таймауте
            httpx.HTTPError: При HTTP ошибке
        """
        url = self._build_url(path)
        last_exception: Exception | None = None

        for attempt in range(max(self.retries, 1)):  # ← минимум 1 попытка
            try:
                self.logger.debug("%s %s params=%s", method, url, params)

                response = await self._client.request(
                    method=method,
                    url=url,
                    params=params,
                    json=json,
                    headers=headers,
                )

                response.raise_for_status()
                return response.json()  # type: ignore[no-any-return]

            except (httpx.TimeoutException, httpx.ReadTimeout) as e:
                last_exception = e
                if attempt < self.retries - 1:
                    wait_time = self.backoff * (2**attempt)
                    self.logger.warning("Timeout, retrying in %fs...", wait_time)
                    await asyncio.sleep(wait_time)
                else:
                    self.logger.error("Timeout after %d attempts", self.retries)

            except httpx.HTTPStatusError as e:
                last_exception = e
                # 5xx ошибки - retry
                if e.response.status_code >= 500 and attempt < self.retries - 1:
                    wait_time = self.backoff * (2**attempt)
                    self.logger.warning("Server error, retrying in %fs...", wait_time)
                    await asyncio.sleep(wait_time)
                else:
                    self.logger.error("HTTP error: %s", e)

        raise last_exception or RuntimeError("Request failed with no exception")

    async def _get(self, path: str, **kwargs) -> dict:
        """GET запрос."""
        return await self._request("GET", path, **kwargs)

    async def close(self) -> None:
        """Закрыть HTTP клиент."""
        await self._client.aclose()
