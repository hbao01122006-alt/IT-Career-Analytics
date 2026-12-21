"""Streamlit AppTest: kiểm tra luồng năm trang. Không phải kiểm thử ảnh trình duyệt."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['Tổng quan', 'Hồ sơ năng lực', 'Phân tích danh sách', 'Huấn luyện mô hình', 'Đánh giá mô hình']


def run():
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=60)

    def clean(label):
        if len(app.exception):
            raise RuntimeError(f'{label}: {app.exception[0].message}')
        if len(app.error):
            raise RuntimeError(f'{label}: unexpected error displayed')
        print(f'PASS: {label}', flush=True)

    def click(label):
        next(b for b in app.button if b.label == label).click().run()

    from core.auth import credentials
    username, password = credentials()
    app.run()
    clean('login page')
    assert 'authenticated' not in app.session_state or not app.session_state['authenticated']
    assert not len(app.sidebar.radio)
    app.text_input(key='login_username').set_value(username)
    app.text_input(key='login_password').set_value(password + '_wrong')
    click('Đăng nhập')
    assert len(app.error) == 1 and not len(app.exception)
    assert not len(app.sidebar.radio)
    click('Trải nghiệm với tư cách khách')
    clean('guest access after a failed login')
    assert app.session_state['guest_mode']
    for key in ('authenticated', 'auth_user', 'login_error', 'login_username', 'login_password'):
        assert key not in app.session_state
    for page in PAGES:
        app.sidebar.radio(key='nav').set_value(page).run()
        clean('guest ' + page)
    app.sidebar.radio(key='nav').set_value('Huấn luyện mô hình').run()
    click('Huấn luyện mô hình')
    clean('guest training')
    assert app.session_state['lab_result']['n_train'] == 480
    app.sidebar.radio(key='nav').set_value('Tổng quan').run()
    app.selectbox(key='demo_case').set_value('tie').run()
    click('Áp dụng hồ sơ mẫu')
    assert set(app.session_state['personal_scores'].values()) == {7.5}
    click('Thoát chế độ khách')
    clean('guest exit')
    assert not len(app.sidebar.radio)
    for key in ('guest_mode', 'nav', 'personal_scores', 'lab_result', 'lab_model', 'score_oop'):
        assert key not in app.session_state
    app.text_input(key='login_username').set_value(username)
    app.text_input(key='login_password').set_value(password)
    click('Đăng nhập')
    clean('authenticated home')
    assert app.session_state['authenticated']
    assert 'guest_mode' not in app.session_state
    assert app.session_state['personal_scores']['oop'] == 8.5
    assert 'login_password' not in app.session_state
    for page in PAGES:
        app.sidebar.radio(key='nav').set_value(page).run()
        clean(page)
    app.sidebar.radio(key='nav').set_value('Huấn luyện mô hình').run()
    click('Huấn luyện mô hình')
    clean('live training')
    assert app.session_state['lab_result']['n_train'] == 480
    click('Chạy thực nghiệm so sánh')
    clean('configuration comparison')
    app.sidebar.radio(key='nav').set_value('Đánh giá mô hình').run()
    app.sidebar.selectbox(key='model_name').set_value('Random Forest').run()
    clean('Random Forest evaluation')
    app.sidebar.radio(key='nav').set_value('Phân tích danh sách').run()
    clean('batch page')
    app.sidebar.radio(key='nav').set_value('Tổng quan').run()
    app.selectbox(key='demo_case').set_value('partial').run()
    click('Áp dụng hồ sơ mẫu')
    clean('partial demo opens personal page')
    assert app.session_state['nav'] == 'Hồ sơ năng lực'
    assert app.session_state['personal_scores']['oop'] == 0.0
    assert app.session_state['personal_scores']['hoc_may'] is None
    assert app.session_state['personal_is_sample']
    click('Dùng lại bộ điểm mẫu')
    clean('reset demo')
    assert any('Bài tập gợi ý' in el.value and '2,60' in el.value for el in app.markdown)
    assert app.number_input(key='score_co_so_lap_trinh').value == 9.0
    assert app.number_input(key='score_oop').value == 8.5
    app.selectbox(key='explain_model').set_value('Random Forest').run()
    clean('explain Random Forest')
    click('Nhập hồ sơ trống')
    clean('blank form')
    assert app.number_input(key='score_oop').value is None
    app.number_input(key='score_oop').set_value(0.0)
    click('Phân tích kết quả')
    clean('submit zero and missing points')
    assert app.session_state['personal_scores']['oop'] == 0.0
    assert app.session_state['personal_scores']['hoc_may'] is None
    click('Dùng lại bộ điểm mẫu')
    clean('restore complete profile')
    app.sidebar.radio(key='nav').set_value('Tổng quan').run()
    app.selectbox(key='demo_case').set_value('tie').run()
    click('Áp dụng hồ sơ mẫu')
    clean('tied profile')
    assert any('Bốn nhóm đồng điểm' in el.value for el in app.markdown)
    assert not any('Lộ trình theo hướng' in el.value for el in app.markdown)
    assert set(app.session_state['personal_scores'].values()) == {7.5}
    click('Đăng xuất')
    clean('logout')
    assert 'authenticated' not in app.session_state
    assert 'personal_scores' not in app.session_state
    assert not len(app.sidebar.radio)
    print('PASS: Streamlit smoke tests. Browser layout still needs manual checks.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(run())
    except Exception as exc:
        print(f'FAIL: {type(exc).__name__}: {exc}', file=sys.stderr)
        sys.exit(1)
