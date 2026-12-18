"""Trang dang nhap; trang chinh chi duoc hien thi sau khi xac thuc."""
import os
import streamlit as st
from core.auth import authenticate, clear_session, DEMO_USERNAME, DEMO_PASSWORD
from ui.ui_style import hero


def login_submit():
    # Callback chay truoc lan rerun, do do co the xoa widget mat khau.
    username = st.session_state.get('login_username', '')
    password = st.session_state.pop('login_password', '')
    try:
        valid = authenticate(username, password)
    except ValueError:
        st.session_state.login_error = 'Cấu hình tài khoản chưa đầy đủ. Kiểm tra README.'
        return
    if valid:
        clear_session(st.session_state)
        st.session_state.authenticated = True
        st.session_state.auth_user = username.strip()
    else:
        st.session_state.login_error = 'Tên đăng nhập hoặc mật khẩu không đúng.'


def require_login():
    """Chan toan bo dashboard truoc khi khoi tao mo hinh hoac nhap diem."""
    if st.session_state.get('authenticated', False):
        return
    st.markdown('''<style>
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {display:none!important;}
    .block-container {max-width:1100px;padding-top:4rem;}
    .login-intro {padding:1rem .4rem;line-height:1.65;}
    </style>''', unsafe_allow_html=True)
    hero('IT Career Analytics', 'Khám phá năng lực học tập · Định hướng nghề nghiệp CNTT', illustration=True)
    left, right = st.columns([1.1, 1], gap='large')
    with left:
        st.markdown('### Từ kết quả học tập đến định hướng nghề nghiệp')
        st.markdown('Phân tích điểm 12 môn học, trực quan hóa 4 nhóm năng lực và so sánh kết quả dự đoán của Decision Tree và Random Forest.')
        st.markdown('**01** · Phân tích năng lực cá nhân\n\n**02** · Phân tích danh sách sinh viên\n\n**03** · Huấn luyện và đánh giá mô hình học máy')
        st.caption('Đồ án chuyên ngành · Hoàng Gia Bảo · 24CNTT2')
    with right:
        with st.container(border=True):
            st.subheader('Đăng nhập')
            st.caption('Nhập thông tin để truy cập hệ thống.')
            with st.form('login_form', clear_on_submit=False):
                st.text_input('Tên đăng nhập', key='login_username', placeholder='Tên tài khoản')
                st.text_input('Mật khẩu', type='password', key='login_password', placeholder='Nhập mật khẩu')
                st.form_submit_button('Đăng nhập', type='primary', use_container_width=True, on_click=login_submit)
            if st.session_state.get('login_error'):
                st.error(st.session_state.login_error)
            if 'CAREER_USERNAME' not in os.environ and 'CAREER_PASSWORD' not in os.environ:
                st.caption(f'Tài khoản demo: {DEMO_USERNAME} · Mật khẩu: {DEMO_PASSWORD}')
            st.caption('Xác thực demo phục vụ học tập, không phải hệ thống quản lý tài khoản thật.')
    st.stop()


def logout():
    clear_session(st.session_state)
