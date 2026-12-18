"""Các thành phần trình bày tĩnh. Không chứa xử lý điểm hay huấn luyện."""
from html import escape
import streamlit as st


def apply_style():
    st.markdown('''<style>
    .block-container {max-width:1500px;padding:1.8rem 2.2rem 3rem;}
    [data-testid="stSidebar"] {background:#101f35;}
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:1.1rem;}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {color:#e3ecff;}
    [data-testid="stSidebar"] [data-testid="stRadio"] label {padding:.7rem .6rem;border-radius:9px;margin:.13rem 0;width:100%;}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {background:#2059d1;box-shadow:0 4px 14px #10254855;}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#304963;}
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked):hover {background:#2059d1;}
    [data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {font-size:.94rem;font-weight:550;}
    [data-testid="stSidebar"] hr {border-color:#526580;}
    .brand {display:flex;align-items:center;gap:10px;color:#fff;margin:.3rem 0 1.8rem;}
    .brand strong {font-size:1.28rem;line-height:1.2;display:block;}
    .brand small {font-size:.66rem;letter-spacing:.09em;color:#b5c9ed;display:block;margin-top:6px;}
    .hero {display:flex;align-items:center;gap:1rem;position:relative;overflow:hidden;background:linear-gradient(112deg,#122746 0%,#17478c 72%,#2863b5 100%);color:white;padding:1.65rem 1.8rem;border-radius:18px;margin-bottom:1rem;}
    .hero .hero-copy {flex:1;min-width:0;z-index:1;}
    .hero .eyebrow {font-size:.69rem;letter-spacing:.12em;color:#cbdfff;font-weight:700;margin-bottom:.65rem;}
    .hero h2 {color:#fff!important;margin:0;padding:0;font-size:clamp(1.4rem,2.15vw,2.05rem);line-height:1.24;font-weight:750;}
    .hero p {color:#e5eeff;margin:.7rem 0 0;font-size:.94rem;line-height:1.55;max-width:850px;}
    .hero-art {width:27%;min-width:140px;max-width:280px;flex-shrink:0;}
    .process {display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:.7rem;margin:.8rem 0 1rem;}
    .process-item {background:#e8f0ff;color:#17335b;border:1px solid #d8e4fa;border-radius:12px;padding:.8rem;display:flex;align-items:center;gap:.6rem;line-height:1.3;font-size:.84rem;font-weight:650;}
    .process-item:nth-child(2),.process-item:nth-child(3) {background:#efebff;border-color:#e2dbfc;color:#3e3374;}
    .process-item:nth-child(5) {background:#e4f4f0;border-color:#d6eae4;color:#1c554e;}
    .process-num {font-size:.76rem;flex:none;border-radius:7px;background:#ffffffb0;color:#2454a9;padding:.34rem .42rem;font-weight:800;}
    .section-label {margin:1.1rem 0 .55rem;}
    .section-label h3 {margin:0;padding:0;font-size:1.25rem;line-height:1.35;}
    .section-label p {margin:.3rem 0 0;font-size:.82rem;opacity:.78;}
    [data-testid="stMetric"] {padding:1rem 1.05rem;border:1px solid rgba(100,116,139,.22);border-radius:13px;box-shadow:0 2px 8px #17253b08;}
    [data-testid="stMetricValue"] {font-size:1.55rem;font-weight:750;}
    [data-testid="stMetricLabel"] {white-space:normal;}
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius:14px;}
    .stButton button,.stDownloadButton button,.stFormSubmitButton button {border-radius:9px;font-weight:650;}
    .stNumberInput [data-baseweb="input"] {border-radius:8px;}
    [data-testid="stVerticalBlockBorderWrapper"] {box-shadow:0 3px 14px #17253b08;}
    [data-testid="stSidebar"] .stButton button {background:#253a57;color:#fff;border:1px solid #456080;}
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] {color:#17253b;}
    .stButton button[kind="primary"],.stFormSubmitButton button[kind="primary"] {box-shadow:0 4px 10px #2563eb28;}
    [data-testid="stDataFrame"] {border-radius:10px;overflow:hidden;}
    @media (max-width:1000px) {.block-container{padding:1.6rem 1rem}.process{grid-template-columns:repeat(3,minmax(0,1fr));}.hero-art{width:22%;}}
    @media (max-width:650px) {.hero{padding:1.15rem}.hero-art{display:none}.process{grid-template-columns:repeat(2,minmax(0,1fr));}.block-container{padding-top:1.8rem}.process-item{font-size:.8rem;}}
    </style>''',unsafe_allow_html=True)


# SVG trang trí tự vẽ bằng hình học, không phải ảnh giao diện giả.
CAP = '''<svg viewBox="0 0 54 48" width="48" height="44" aria-hidden="true"><path d="M2 15L27 2l25 13-25 13Z" fill="#8bb7ff"/><path d="M11 23v13l16 9 16-9V23L27 32Z" fill="#4682ef"/><path d="M49 17v18" stroke="#8bb7ff" stroke-width="3"/><circle cx="49" cy="37" r="3" fill="#8bb7ff"/></svg>'''
ART = '''<svg class="hero-art" viewBox="0 0 280 190" aria-hidden="true"><circle cx="160" cy="86" r="83" fill="#83adff" opacity=".24"/><rect x="24" y="26" width="151" height="105" rx="10" fill="#94bdff"/><rect x="33" y="35" width="133" height="88" rx="5" fill="#17335d"/><path d="M79 61L59 78l20 17m40-34 20 17-20 17M106 53L92 104" fill="none" stroke="#86c8ff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="M24 131h151l29 20c3 4 0 8-7 8H10c-7 0-10-5-4-9Z" fill="#b8d1ff"/><path d="M60 139h78l10 8H48Z" fill="#6188c2"/><rect x="157" y="134" width="112" height="18" rx="4" fill="#9ab6ff"/><rect x="163" y="139" width="102" height="9" rx="2" fill="#f8fbff"/><rect x="148" y="115" width="110" height="18" rx="4" fill="#c2a8ff"/><rect x="153" y="119" width="100" height="10" rx="2" fill="#f8fbff"/><path d="M153 75l53-25 61 25-61 26Z" fill="#112f5c"/><path d="M176 88v18q31 18 61 0V88l-31 14Z" fill="#204d89"/><path d="M260 80v29" stroke="#17335d" stroke-width="3"/><circle cx="260" cy="111" r="4" fill="#17335d"/></svg>'''


def brand():
    st.markdown(f'<div class="brand">{CAP}<div><strong>IT Career<br>Analytics</strong><small>ĐỒ ÁN CHUYÊN NGÀNH</small></div></div>',unsafe_allow_html=True)


def hero(title, description, illustration=False):
    st.markdown(f'<div class="hero"><div class="hero-copy"><div class="eyebrow">IT CAREER ANALYTICS / LEARNING & CAREER LAB</div><h2>{escape(title)}</h2><p>{escape(description)}</p></div>{ART if illustration else ""}</div>',unsafe_allow_html=True)


def process_strip():
    steps=["Dữ liệu 12 môn","Tiền xử lý","Huấn luyện ML","Đánh giá mô hình","Định hướng nghề nghiệp"]
    items=''.join(f'<div class="process-item"><span class="process-num">0{i}</span><span>{escape(text)}</span></div>' for i,text in enumerate(steps,1))
    st.markdown(f'<div class="process">{items}</div>',unsafe_allow_html=True)


def section_label(title, subtitle):
    st.markdown(f'<div class="section-label"><h3>{escape(title)}</h3><p>{escape(subtitle)}</p></div>',unsafe_allow_html=True)
