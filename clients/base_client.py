import requests


class BaseClient:
    """Base HTTP client encapsulating session management and URL construction."""

    def __init__(self, session: requests.Session, base_url: str) -> None:
        self.session = session
        self.base_url = base_url.rstrip("/")

    def _url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.get(self._url(endpoint), **kwargs)

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.post(self._url(endpoint), **kwargs)

    def put(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.put(self._url(endpoint), **kwargs)

    def patch(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.patch(self._url(endpoint), **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        return self.session.delete(self._url(endpoint), **kwargs)