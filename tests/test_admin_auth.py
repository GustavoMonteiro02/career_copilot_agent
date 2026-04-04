import unittest
from fastapi.testclient import TestClient

from app.main import app


class AdminAuthTests(unittest.TestCase):
    def test_admin_status_requires_bearer_token(self) -> None:
        client = TestClient(app)
        response = client.get('/admin/status')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()
