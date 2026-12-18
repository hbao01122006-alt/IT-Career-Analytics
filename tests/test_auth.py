"""Tests for the local demo login (no Streamlit or network required)."""
import os
import unittest
from unittest.mock import patch
from core.auth import authenticate, credentials, clear_session, DEMO_USERNAME, DEMO_PASSWORD


class AuthTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    def test_demo_login(self):
        self.assertTrue(authenticate(DEMO_USERNAME, DEMO_PASSWORD))
        self.assertTrue(authenticate('  sinhvien  ', DEMO_PASSWORD))

    @patch.dict(os.environ, {}, clear=True)
    def test_wrong_credentials(self):
        self.assertFalse(authenticate(DEMO_USERNAME, 'wrong'))
        self.assertFalse(authenticate('other', DEMO_PASSWORD))
        self.assertFalse(authenticate('', ''))
        self.assertFalse(authenticate(None, None))
        self.assertFalse(authenticate(DEMO_USERNAME, DEMO_PASSWORD + ' '))

    @patch.dict(os.environ, {'CAREER_USERNAME':'custom', 'CAREER_PASSWORD':'example-local-pass'}, clear=True)
    def test_custom_credentials_replace_demo(self):
        self.assertTrue(authenticate('custom', 'example-local-pass'))
        self.assertFalse(authenticate(DEMO_USERNAME, DEMO_PASSWORD))

    @patch.dict(os.environ, {'CAREER_USERNAME':'custom'}, clear=True)
    def test_incomplete_config_fails_closed(self):
        with self.assertRaises(ValueError):
            credentials()

    def test_logout_clears_profile_and_login(self):
        state = {'authenticated': True, 'auth_user':'sinhvien', 'personal_scores': {'oop':8}, 'nav':'Hồ sơ năng lực'}
        clear_session(state)
        self.assertEqual(state, {})


if __name__ == '__main__':
    unittest.main()
