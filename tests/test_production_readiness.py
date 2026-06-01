import unittest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app


class ProductionReadinessTests(unittest.TestCase):
    def test_settings_default_to_auth_enabled(self) -> None:
        settings = Settings()
        self.assertTrue(settings.auth_enabled)

    def test_readiness_accepts_signup_based_auth_when_enabled(self) -> None:
        settings = Settings(auth_enabled=True, api_token='')
        report = settings.readiness_report()
        self.assertTrue(report['ready'])
        self.assertTrue(report['services']['auth']['enabled'])
        self.assertTrue(report['services']['auth']['open_signup'])

    def test_invalid_cookie_samesite_is_not_ready(self) -> None:
        settings = Settings(COOKIE_SAMESITE='invalid')
        report = settings.readiness_report()
        self.assertFalse(report['ready'])
        self.assertTrue(any('cookie_samesite' in issue.lower() for issue in report['issues']))

    def test_health_ready_returns_json(self) -> None:
        client = TestClient(app)
        response = client.get('/health/ready')
        self.assertIn(response.status_code, {200, 503})
        self.assertIn('ready', response.json())


if __name__ == '__main__':
    unittest.main()
