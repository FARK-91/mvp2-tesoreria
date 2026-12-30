import asyncio
import json
import os
import unittest

from app.main import app


def call_asgi(
    method: str,
    path: str,
    body: dict | None = None,
    auth_token: str | None = None,
) -> tuple[int, dict]:
    raw_body = json.dumps(body).encode("utf-8") if body is not None else b""
    headers = []
    if body is not None:
        headers.append((b"content-type", b"application/json"))
    if auth_token is not None:
        headers.append((b"authorization", f"Bearer {auth_token}".encode("utf-8")))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("utf-8"),
        "query_string": b"",
        "headers": headers,
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }
    sent = False
    status_code = 0
    response_body = bytearray()

    async def receive() -> dict:
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": raw_body, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict) -> None:
        nonlocal status_code
        if message["type"] == "http.response.start":
            status_code = message["status"]
        elif message["type"] == "http.response.body":
            response_body.extend(message.get("body", b""))

    asyncio.run(app(scope, receive, send))
    parsed = json.loads(response_body.decode("utf-8")) if response_body else {}
    return status_code, parsed


class TestAuthLogin(unittest.TestCase):
    def setUp(self) -> None:
        os.environ["ANALYST_USERNAME"] = "analista"
        os.environ["ANALYST_PASSWORD"] = "secreto-test-123"

    def test_login_with_valid_credentials_returns_200_and_session(self) -> None:
        status, body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "secreto-test-123"},
        )
        self.assertEqual(status, 200)
        self.assertIn("access_token", body)
        self.assertTrue(len(body["access_token"]) > 0)
        self.assertEqual(body.get("token_type"), "bearer")

    def test_login_with_invalid_credentials_returns_401(self) -> None:
        status, body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "wrong-password"},
        )
        self.assertEqual(status, 401)
        self.assertIn("detail", body)

    def test_get_movements_without_session_returns_401(self) -> None:
        status, body = call_asgi("GET", "/movements")
        self.assertEqual(status, 401)
        self.assertNotIn("movements", body)

    def test_get_movements_with_session_returns_only_pending_exact_amounts(self) -> None:
        login_status, login_body = call_asgi(
            "POST",
            "/auth/login",
            {"username": "analista", "password": "secreto-test-123"},
        )
        self.assertEqual(login_status, 200)
        token = login_body["access_token"]

        status, body = call_asgi("GET", "/movements", auth_token=token)
        self.assertEqual(status, 200)
        movements = body.get("movements", [])
        self.assertTrue(len(movements) > 0)
        for item in movements:
            self.assertEqual(item["status"], "pending")
            for field in (
                "movement_date",
                "bank_account_number",
                "reference",
                "description",
                "amount",
                "currency",
            ):
                self.assertIn(field, item)
            self.assertRegex(item["amount"], r"^-?\d+\.\d{2}$")


if __name__ == "__main__":
    unittest.main()
