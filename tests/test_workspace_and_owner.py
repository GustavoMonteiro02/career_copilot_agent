import os
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.repositories import auth_repository
from app.repositories.auth_repository import get_auth_repository


class WorkspaceRouteTests(unittest.TestCase):
    def test_workspace_status_is_available_to_logged_in_user(self) -> None:
        client = TestClient(app)
        suffix = uuid4().hex[:8]
        username = f'workspace-{suffix}'
        email = f'{username}@example.com'
        password = 'StrongPass123'

        signup = client.post('/auth/signup', json={
            'username': username,
            'email': email,
            'password': password,
            'display_name': 'Workspace User',
        })
        self.assertEqual(signup.status_code, 201)
        login = client.post('/auth/login', json={'identifier': username, 'password': password})
        self.assertEqual(login.status_code, 200)

        status_response = client.get('/workspace/status')
        self.assertEqual(status_response.status_code, 200)
        payload = status_response.json()
        self.assertEqual(payload['user_id'], signup.json()['user_id'])


class OwnerConfigurationTests(unittest.TestCase):
    def test_configured_owner_email_becomes_owner(self) -> None:
        owner_email = f'owner-{uuid4().hex[:8]}@example.com'
        previous = os.environ.get('OWNER_EMAILS')
        try:
            os.environ['OWNER_EMAILS'] = owner_email
            get_settings.cache_clear()
            auth_repository._repo = None
            repo = get_auth_repository()
            user = repo.create_user(username=f'owner-{uuid4().hex[:6]}', email=owner_email, password='StrongPass123', display_name='Configured Owner')
            self.assertEqual(user['role'], 'owner')
        finally:
            if previous is None:
                os.environ.pop('OWNER_EMAILS', None)
            else:
                os.environ['OWNER_EMAILS'] = previous
            get_settings.cache_clear()
            auth_repository._repo = None


if __name__ == '__main__':
    unittest.main()
