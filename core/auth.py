"""Xac thuc cuc bo cho demo. Khong phai he thong tai khoan production."""
import hmac
import os

DEMO_USERNAME = 'sinhvien'
DEMO_PASSWORD = 'Demo@123'


def credentials():
    """Dung cap bien moi truong neu da cau hinh; mac dinh la tai khoan demo."""
    username = os.environ.get('CAREER_USERNAME')
    password = os.environ.get('CAREER_PASSWORD')
    if username is None and password is None:
        return DEMO_USERNAME, DEMO_PASSWORD
    if not username or not password:
        raise ValueError('Can dat ca CAREER_USERNAME va CAREER_PASSWORD.')
    return username, password


def authenticate(username, password):
    """Kiem tra thong tin nhap; khong ghi mat khau vao file hoac log."""
    expected_user, expected_password = credentials()
    if not isinstance(username, str) or not isinstance(password, str):
        return False
    user_ok = hmac.compare_digest(username.strip().encode('utf-8'), expected_user.encode('utf-8'))
    password_ok = hmac.compare_digest(password.encode('utf-8'), expected_password.encode('utf-8'))
    return user_ok and password_ok


def clear_session(state):
    """Dang xuat va xoa du lieu diem, bo loc va phien dang nhap hien tai."""
    for key in list(state.keys()):
        del state[key]
