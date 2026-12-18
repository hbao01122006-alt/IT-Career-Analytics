"""Hiển thị kết quả cá nhân và đánh giá mô hình."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from core.preprocessing import FEATURES, GROUP_NAMES, csv_export
from ui.charts import tree_figure
from core.profile_tools import prediction_details, tree_path, forest_votes


def score_text(value):
    return 'Chưa học' if value is None else f'{value:.2f}/10'


def show_partial(summary):
    st.subheader('Mức độ hoàn thành hồ sơ')
    a,b=st.columns(2)
    a.metric('Số môn có điểm', f"{summary['n']}/12")
    b.metric('TB các môn có điểm', score_text(summary['mean']))
    st.progress(summary['n']/12)
    st.caption('Điểm 0 là điểm hợp lệ. Ô trống là môn chưa học; không đưa vào phép tính trung bình.')
    rows=[{'Nhóm':GROUP_NAMES[g],'Trung bình môn đã học':summary['groups'][g],
           'Số môn có điểm':f"{summary['counts'][g]}/3"} for g in FEATURES]
    st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
    known=[g for g in FEATURES if summary['counts'][g]]
    if known:
        fig=go.Figure(go.Bar(x=[GROUP_NAMES[g] for g in known],y=[summary['groups'][g] for g in known],
                             marker_color='#2563eb',text=[f"{summary['counts'][g]}/3 môn" for g in known],textposition='auto'))
        fig.update_layout(yaxis=dict(range=[0,10],title='Điểm /10'),height=300,margin=dict(l=10,r=10,t=10,b=10))
        st.plotly_chart(fig,use_container_width=True)
    st.info('Kết quả tạm thời: chưa xếp hạng tổng hợp hoặc dùng mô hình ML vì thiếu môn. Điểm nhóm tính từ số môn đã học; không so sánh như hồ sơ đầy đủ.')


def explain_page_section(models, model_name, scores):
    with st.expander('Vì sao mô hình dự đoán như vậy?',expanded=False):
        model=models[model_name]
        pred, probs=prediction_details(model,scores)
        st.markdown(f'**{model_name}: {pred}**')
        st.caption('Tỷ lệ đầu ra predict_proba trên nhãn mô phỏng, không phải xác suất bạn phù hợp với nghề thực tế.')
        for label,prob in sorted(probs.items(),key=lambda x:-x[1]):
            a,b=st.columns([3,1]); a.write(label); b.write(f'{prob:.1%}'); st.progress(min(1.0,max(0.0,prob)))
        if model_name=='Random Forest':
            votes=forest_votes(model,scores)
            st.write('**Số cây có nhãn dự đoán đứng đầu**')
            st.dataframe(pd.DataFrame([{'Nhãn':k,'Số cây':v} for k,v in votes.items()]),hide_index=True,use_container_width=True)
            st.caption('Random Forest lấy trung bình phân bố lớp của các cây để chọn nhãn, không nhất thiết trùng với đa số phiếu nhãn thắng.')
        path=tree_path(models['Decision Tree'],scores)
        st.write('**Đường đi của Decision Tree đã huấn luyện**')
        st.caption('Đây là đường đi của cây quyết định độc lập, không phải giải thích riêng cho cả rừng.')
        for i,step in enumerate(path['steps'],1):
            st.write(f"{i}. {step['nhom']}: {step['diem']:.2f} {step['phep_so_sanh']} {step['nguong']:.6f} (nút {step['nut']})")
        st.success(f"Nút lá {path['leaf']} → {path['prediction']} · {path['leaf_samples']} mẫu train tại lá")
        st.caption('Ngưỡng hiển thị được làm tròn; nhánh lấy từ đường đi thực tế của sklearn.')


def evaluation_extras(metrics,models):
    st.subheader('Kiểm định chéo 5-fold và chênh lệch train/test')
    rows=[]
    for name,item in metrics['models'].items():
        rows.append({'Phương pháp':name,'Train':item['train_accuracy'],'CV trung bình':item['cv_mean'],
                     'CV độ lệch chuẩn':item['cv_std'],'Test':item['accuracy'],
                     'Train - Test':item['train_accuracy']-item['accuracy']})
    folds=metrics['baseline_cv_scores']
    rows.append({'Phương pháp':'Quy tắc điểm cao nhất','CV trung bình':sum(folds)/len(folds),
                 'CV độ lệch chuẩn':float(pd.Series(folds).std(ddof=0)),'Test':metrics['baseline_accuracy']})
    table=pd.DataFrame(rows)
    st.dataframe(table.style.format({c:'{:.2%}' for c in table.columns if c!='Phương pháp'},na_rep='—'),hide_index=True,use_container_width=True)
    st.caption('CV chỉ chia 480 mẫu train thành 5 phần phân tầng (384 train / 96 validation mỗi fold); 120 test giữ riêng. Độ lệch chuẩn mô tả độ dao động 5 fold. Chênh train/test lớn là dấu hiệu cần xem xét overfitting, chưa phải kết luận chắc chắn.')
    all_folds={n:m['cv_scores'] for n,m in metrics['models'].items()}; all_folds['Quy tắc điểm cao nhất']=folds
    cv_table=pd.DataFrame(all_folds,index=range(1,6)).rename_axis('Fold').reset_index()
    st.plotly_chart(px.line(cv_table,x='Fold',y=list(all_folds),markers=True).update_layout(yaxis=dict(range=[0,1],tickformat='.0%'),height=320),use_container_width=True)
    st.download_button('Tải kết quả kiểm định CSV',csv_export(table),'kiem_dinh_mo_hinh.csv','text/csv')
    st.subheader('Kiểm tra chất lượng bộ dữ liệu')
    audit=metrics['data_audit']
    a,b,c=st.columns(3); a.metric('Ô điểm thiếu',audit['missing_cells']); b.metric('Dòng điểm lặp',audit['duplicate_score_rows']); c.metric('Mã mẫu khác nhau',audit['unique_student_codes'])
    st.bar_chart(pd.Series(audit['class_counts'],name='Số mẫu'))
    st.caption('Dữ liệu cân bằng do cách sinh mẫu, không đại diện phân bố thực tế. Không thay nhãn, sinh thêm dữ liệu hay chỉnh tham số chỉ để nâng Accuracy.')
    st.markdown('**Cây quyết định (3 tầng đầu)**')
    st.plotly_chart(tree_figure(models['Decision Tree']),use_container_width=True)
    st.caption('Các nút hiển thị từ cây đã huấn luyện; phần sâu hơn được rút gọn. Các điều kiện sklearn dùng <= đi trái, > đi phải.')

