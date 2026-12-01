"""HTTP client for the website's ERP pull API. No Frappe dependency; the session is injectable."""

from __future__ import annotations

from typing import Any, Protocol
from urllib.parse import urlsplit

from .web_intake_contract import LeadPage, parse_page

USER_AGENT = "ITSystems-ERP-intake/1"


class WebsiteError(Exception):
	"""Base class. Messages never contain the token or personal data."""


class WebsiteAuthError(WebsiteError):
	"""401/403/404: wrong or missing token, or the API is disabled. Retrying will not help."""


class WebsiteUnavailable(WebsiteError):
	"""Network error, timeout, 429 or 5xx. Retry later."""


class HttpSession(Protocol):
	def request(self, method: str, url: str, **kwargs: Any) -> Any: ...


def normalise_base_url(url: str) -> str:
	"""https:// required, except for localhost during development. No trailing slash."""
	url = (url or "").strip().rstrip("/")
	parts = urlsplit(url)
	local = parts.hostname in ("localhost", "127.0.0.1", "host.docker.internal")
	if parts.scheme != "https" and not (parts.scheme == "http" and local):
		raise ValueError("The website URL must start with https://")
	if not parts.hostname or parts.query or parts.fragment:
		raise ValueError("The website URL must be a plain address, e.g. https://itsystems-eg.com")
	return url


class WebsiteClient:
	def __init__(self, base_url: str, token: str, session: HttpSession | None = None, timeout: float = 20):
		if not token:
			raise WebsiteAuthError("No API token is configured")
		self.base_url = normalise_base_url(base_url)
		self._token = token
		self._timeout = timeout
		if session is None:
			import requests

			session = requests.Session()
		self._session = session

	def fetch_page(self, after: str | None, limit: int) -> LeadPage:
		params: dict[str, Any] = {"limit": limit}
		if after:
			params["after"] = after
		return parse_page(self._call("GET", "/api/erp/leads", params=params))

	def acknowledge(self, items: list[dict[str, str]]) -> dict[str, Any]:
		"""`items` = [{"id": lead id, "ticket": Issue name}]; at most 100 per call."""
		if not items:
			return {"acknowledged": 0, "unknown": []}
		result = self._call("POST", "/api/erp/leads/ack", json={"items": items})
		if not isinstance(result, dict) or not isinstance(result.get("acknowledged"), int):
			raise WebsiteError("Unexpected acknowledgement response")
		return result

	def _call(self, method: str, path: str, **kwargs: Any) -> Any:
		headers = {
			"Authorization": f"Bearer {self._token}",
			"Accept": "application/json",
			"User-Agent": USER_AGENT,
		}
		try:
			response = self._session.request(
				method,
				self.base_url + path,
				headers=headers,
				timeout=self._timeout,
				allow_redirects=False,
				**kwargs,
			)
		except Exception as err:  # network errors from requests or the injected session
			raise WebsiteUnavailable(f"{method} {path} failed: {type(err).__name__}") from None

		status = response.status_code
		if status in (401, 403, 404):
			raise WebsiteAuthError(f"{method} {path} returned {status}")
		if status == 429 or status >= 500:
			raise WebsiteUnavailable(f"{method} {path} returned {status}")
		if status != 200:
			raise WebsiteError(f"{method} {path} returned {status}")
		try:
			return response.json()
		except ValueError:
			raise WebsiteError(f"{method} {path} returned invalid JSON") from None
