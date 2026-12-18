"""Trực quan hóa 12 môn trong bộ dữ liệu mô phỏng."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from core.preprocessing import SCORE_COLUMNS, SUBJECTS


def dataset_statistics(data):
    scores=data[SCORE_COLUMNS]
    return scores.describe().T, scores.corr()


def training_data_overview(data):
    desc, corr=dataset_statistics(data)
    for col,label,value in zip(st.columns(3),['Số mẫu','Ô điểm thiếu','Dòng điểm trùng'],[len(data),int(data[SCORE_COLUMNS].isna().sum().sum()),int(data.duplicated(subset=SCORE_COLUMNS).sum())]):
        col.metric(label,value)
    tabs=st.tabs(['Thống kê từng môn','Phân bố điểm','Tương quan 12 môn'])
    with tabs[0]:
        table=desc[['mean','std','min','max']].rename(index=SUBJECTS,columns={'mean':'Trung bình','std':'Độ lệch chuẩn','min':'Nhỏ nhất','max':'Lớn nhất'})
        st.dataframe(table.round(2),use_container_width=True)
        fig=px.bar(table,x='Trung bình',y=table.index,orientation='h',text_auto='.2f',labels={'y':'Môn học'})
        fig.update_layout(height=440,xaxis=dict(range=[0,10]),margin=dict(t=10,b=10,l=5,r=10))
        st.plotly_chart(fig,use_container_width=True,key='eda_means')
    with tabs[1]:
        course=st.selectbox('Chọn môn học',SCORE_COLUMNS,format_func=SUBJECTS.get,key='eda_subject')
        st.plotly_chart(px.histogram(data,x=course,nbins=20,labels={course:SUBJECTS[course]}).update_layout(height=340,xaxis=dict(range=[0,10]),yaxis_title='Số hồ sơ'),use_container_width=True,key='eda_histogram')
    with tabs[2]:
        labels=[f'M{i+1}' for i in range(len(SCORE_COLUMNS))]
        fig=go.Figure(go.Heatmap(z=corr.to_numpy(),x=labels,y=labels,zmin=-1,zmax=1,colorscale='RdBu_r',text=corr.round(2).to_numpy(),texttemplate='%{text}',colorbar=dict(title='r')))
        fig.update_layout(height=480,margin=dict(l=15,r=15,t=15,b=15),yaxis=dict(autorange='reversed'))
        st.plotly_chart(fig,use_container_width=True,key='eda_corr12')
        st.caption('Pearson r từ −1 đến 1: dấu thể hiện chiều liên hệ tuyến tính, độ lớn thể hiện độ mạnh. Tương quan không chứng minh nhân quả.')
        st.dataframe(pd.DataFrame({'Mã':labels,'Môn học':[SUBJECTS[c] for c in SCORE_COLUMNS]}),hide_index=True,use_container_width=True)
    st.caption('Thống kê mô tả dữ liệu mô phỏng, không phải mẫu khảo sát sinh viên thực tế.')
