"""Khối nhận xét dùng chung cho hồ sơ cá nhân và danh sách."""
from html import escape
import streamlit as st
from core.feedback import feedback


def render_summary(summary):
    note = feedback(summary)
    balanced = len(set(summary["groups"].values())) == 1
    label = "Hồ sơ cân bằng" if balanced else "Hướng tham khảo theo điểm nhóm"
    st.markdown(f"""
    <section class="insight">
      <div class="note-label">{label}</div>
      <div class="note-title">{escape(note['title'])}</div>
      <div class="note-body">{escape(note['detail'])}</div>
      <div class="practice"><b>Bài tập gợi ý</b><br>{escape(note['practice'])}</div>
    </section>
    """, unsafe_allow_html=True)
