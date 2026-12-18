"""Trang thực nghiệm: giao diện tách riêng khỏi logic huấn luyện."""
import pandas as pd
import plotly.express as px
import streamlit as st
from core.preprocessing import FEATURES, GROUP_NAMES, csv_export
from ml.generate_data import DATA_PATH
from ml.train_model import file_sha256
from ml.experiments import experiment, compare_configs
from ui.charts import tree_figure
from ui.ui_style import hero


def training_page():
    hero('Phòng thực nghiệm Machine Learning', 'Tự huấn luyện hai thuật toán, thay đổi tham số và so sánh kết quả trên cùng tập huấn luyện.')
    data = pd.read_csv(DATA_PATH)
    signature = file_sha256(DATA_PATH)
    if st.session_state.get('lab_data_signature') != signature:
        for key in ('lab_result','lab_model','lab_comparison'):
            st.session_state.pop(key,None)
        st.session_state.lab_data_signature = signature
    n = len(data)
    n_test = (n+4)//5
    for col,label,value in zip(st.columns(4),['Hồ sơ mô phỏng','Đặc trưng','Train','Test giữ riêng'],[n,4,n-n_test,n_test]):
        col.metric(label,value)
    st.caption('Cùng cách chia phân tầng 80/20, seed 42. Mỗi lần thử dùng 5-fold CV trên train; không dùng test để chọn tham số.')
    left,right=st.columns([1,1.5],gap='large')
    with left:
        with st.container(border=True):
            st.subheader('01 · Cấu hình')
            algorithm=st.selectbox('Thuật toán',['Decision Tree','Random Forest'],key='lab_algorithm')
            default=6 if algorithm=='Decision Tree' else 8
            unlimited=st.checkbox('Không giới hạn độ sâu',key='lab_unlimited')
            depth=st.slider('Độ sâu tối đa',2,15,default,key='lab_depth_'+algorithm,disabled=unlimited)
            if unlimited: depth=None
            trees=st.slider('Số cây',10,200,100,10,key='lab_trees') if algorithm=='Random Forest' else 100
            st.caption('Độ sâu lớn có thể học quá sát train. Random Forest kết hợp nhiều cây; số cây lớn hơn tốn thêm thời gian.')
            if st.button('Huấn luyện mô hình',type='primary',use_container_width=True,key='lab_fit'):
                with st.spinner('Đang huấn luyện và kiểm định chéo...'):
                    try:
                        fitted,result=experiment(data,algorithm,depth,trees)
                        st.session_state.lab_model=fitted
                        st.session_state.lab_result=result
                    except ValueError as err: st.error(str(err))
            st.caption('Thực nghiệm trong phiên hiện tại, không ghi đè mô hình chính dùng để phân tích cá nhân.')
    with right:
        with st.container(border=True):
            st.subheader('02 · Kết quả lần chạy gần nhất')
            result=st.session_state.get('lab_result')
            if result is None:
                st.info('Chọn cấu hình và bấm Huấn luyện mô hình để xem kết quả thật.')
            else:
                st.markdown(f"**{result['algorithm']} · độ sâu {result['depth'] if result['depth'] is not None else 'không giới hạn'}**")
                if result['trees']: st.caption(f"Số cây: {result['trees']}")
                a,b,c=st.columns(3)
                a.metric('Train',f"{result['train']:.2%}")
                b.metric('CV trung bình',f"{result['cv']:.2%}")
                c.metric('Train − CV',f"{result['gap']*100:+.2f} đpt")
                st.caption(f"Đối chứng CV: {result['baseline']:.2%} · Độ lệch chuẩn CV: {result['std']:.2%}")
                fig=px.bar(x=list(range(1,6)),y=result['folds'],labels={'x':'Fold','y':'Accuracy'},text_auto='.1%')
                fig.update_layout(height=260,margin=dict(l=10,r=10,t=15,b=10),yaxis=dict(range=[0,1],tickformat='.0%'))
                st.plotly_chart(fig,use_container_width=True,key='lab_folds')
                st.caption('Chênh lệch Train − CV lớn là dấu hiệu cần kiểm tra overfitting, không phải kết luận tuyệt đối.')
    if st.session_state.get('lab_result') is not None:
        fitted=st.session_state.lab_model
        with st.expander('Giải thích mô hình vừa huấn luyện'):
            importance=pd.DataFrame({'Nhóm năng lực':[GROUP_NAMES[g] for g in FEATURES],'Mức độ quan trọng':fitted.feature_importances_})
            st.plotly_chart(px.bar(importance,x='Mức độ quan trọng',y='Nhóm năng lực',orientation='h').update_layout(height=280),use_container_width=True,key='lab_importance')
            if st.session_state.lab_result['algorithm']=='Decision Tree':
                st.plotly_chart(tree_figure(fitted),use_container_width=True,key='lab_tree')
                st.caption('Ba tầng đầu của cây thực tế. Gini càng nhỏ, nút càng thuần nhất. Các nhánh sâu hơn được rút gọn.')
            st.caption('Feature Importance phản ánh đóng góp trong mô hình, không chứng minh quan hệ nhân quả.')
    st.divider()
    st.subheader('03 · So sánh cấu hình')
    st.caption('Decision Tree: sâu 3, 6, 10, không giới hạn. Random Forest: 50, 100, 200 cây, cùng độ sâu 8. Chỉ so sánh trên train/CV.')
    if st.button('Chạy thực nghiệm so sánh',key='lab_sweep'):
        with st.spinner('Đang thực nghiệm các cấu hình...'):
            try: st.session_state.lab_comparison=(algorithm,compare_configs(data,algorithm))
            except ValueError as err: st.error(str(err))
    if st.session_state.get('lab_comparison') is not None:
        name,table=st.session_state.lab_comparison
        st.markdown(f'**Kết quả so sánh · {name}**')
        fig=px.bar(table,x='Cấu hình',y=['Train','CV trung bình'],barmode='group',color_discrete_sequence=['#94a3b8','#2563eb'])
        fig.update_layout(height=340,yaxis=dict(range=[0,1],tickformat='.0%'),legend_title_text='Chỉ số')
        st.plotly_chart(fig,use_container_width=True,key='lab_compare')
        st.dataframe(table.style.format({c:'{:.2%}' for c in table.columns if c!='Cấu hình'}),hide_index=True,use_container_width=True)
        st.download_button('Tải bảng thực nghiệm CSV',csv_export(table),'thuc_nghiem.csv','text/csv',key='lab_download')
    st.info('Trang Đánh giá mô hình trình bày kết quả test của cấu hình gốc đã lưu. Trang này chỉ nghiên cứu tham số; dữ liệu vẫn là mô phỏng.')
