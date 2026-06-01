import unittest
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


class SignupLoginTests(unittest.TestCase):
    def test_user_must_signup_then_login(self) -> None:
        client = TestClient(app)
        suffix = uuid4().hex[:8]
        username = f'user-{suffix}'
        email = f'{username}@example.com'
        password = 'StrongPass123'

        me_before = client.get('/auth/me')
        self.assertEqual(me_before.status_code, 200)
        self.assertFalse(me_before.json()['authenticated'])

        signup = client.post('/auth/signup', json={
            'username': username,
            'email': email,
            'password': password,
            'display_name': 'Test User',
        })
        self.assertEqual(signup.status_code, 201)
        self.assertTrue(signup.json()['requires_login'])

        protected_before_login = client.get('/profile')
        self.assertEqual(protected_before_login.status_code, 401)

        login = client.post('/auth/login', json={'identifier': username, 'password': password})
        self.assertEqual(login.status_code, 200)
        self.assertTrue(login.json()['authenticated'])
        self.assertIn('set-cookie', {k.lower(): v for k, v in login.headers.items()})

        profile = client.get('/profile')
        self.assertEqual(profile.status_code, 200)

        logout = client.post('/auth/logout')
        self.assertEqual(logout.status_code, 200)

        protected_after_logout = client.get('/profile')
        self.assertEqual(protected_after_logout.status_code, 401)


if __name__ == '__main__':
    unittest.main()
