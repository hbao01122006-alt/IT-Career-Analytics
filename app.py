"""IT Career Analytics - giao diện tập trung 5 trang theo đề cương."""
import csv
import pandas as pd
import streamlit as st
import plotly.express as px
from sklearn.tree import export_text
from core.preprocessing import (GROUPS, FEATURES, GROUP_NAMES, CAREER_BY_GROUP,
                           SCORE_COLUMNS, EXAMPLE, strongest_groups,
                           read_csv_file, filter_results, csv_export)
from core.career import ROADMAPS, rank_careers, weakest_subjects
from ml.generate_data import DATA_PATH, SAMPLE_PATH
from ml.train_model import load_models, model_bundle_signature
from core.demo_profiles import DEMO_NAMES, demo_scores
from core.profile_tools import summarize, batch_with_missing, normalize_scores
from ui.profile_pages import show_partial, explain_page_section, evaluation_extras
from ui.training_page import training_page
from ui.charts import group_bar, group_radar, confusion_chart, correlation_chart, career_chart

st.set_page_config(page_title="IT Career Analytics", page_icon="🎓", layout="wide")

# Giao diện navy - trắng theo bản thiết kế đã duyệt. Không thay đổi logic ML.
from ui.ui_style import apply_style, hero, brand, section_label
from ui.summary import render_summary
apply_style()

# Cả hai chế độ dùng chung mô hình gốc, mỗi phiên có dữ liệu riêng.
from ui.login import require_session, logout
require_session()


@st.cache_resource
def get_models(bundle_signature):
    # Thay dữ liệu, metrics hoặc file model sẽ kích hoạt kiểm tra lại.
    return load_models()


try:
    models, metrics = get_models(model_bundle_signature())
except (OSError, ValueError, KeyError, RuntimeError) as err:
    st.error('Không thể khởi tạo mô hình. Kiểm tra dữ liệu huấn luyện hoặc chạy python start.py --check.')
    st.caption(str(err))
    st.stop()
# Năm trang tập trung vào mục tiêu đề cương.
PAGES = ["Tổng quan", "Hồ sơ năng lực", "Phân tích danh sách", "Huấn luyện mô hình", "Đánh giá mô hình"]
if "personal_scores" not in st.session_state:
    st.session_state.personal_scores = normalize_scores(EXAMPLE)
    st.session_state.personal_is_sample = True
with st.sidebar:
    brand()
page = st.sidebar.radio("CHỨC NĂNG", PAGES, key="nav", format_func=lambda name: {"Tổng quan":"⌂  Tổng quan", "Hồ sơ năng lực":"◉  Phân tích cá nhân", "Phân tích danh sách":"▤  Phân tích dữ liệu", "Huấn luyện mô hình":"◇  Huấn luyện mô hình", "Đánh giá mô hình":"▥  Đánh giá mô hình"}[name])
st.sidebar.divider()
# Chọn mô hình chỉ ở trang thực sự cần một mô hình. Hồ sơ cá nhân đối chiếu cả hai.
if page in ("Phân tích danh sách", "Đánh giá mô hình"):
    model_name = st.sidebar.selectbox("Mô hình đang xem", list(models), key="model_name")
else:
    model_name = "Decision Tree"
model = models[model_name]
st.sidebar.caption("Dữ liệu mô phỏng · Kết quả định hướng chỉ mang tính tham khảo.")
st.sidebar.divider()
st.sidebar.markdown("**Hoàng Gia Bảo · 24CNTT2**")
st.sidebar.caption("GVHD: TS. Phạm Anh Phương")
st.sidebar.caption("Đồ án chuyên ngành · 2026")
if st.session_state.get("guest_mode", False):
    st.sidebar.markdown("**Chế độ khách**")
    st.sidebar.caption("Khi thoát, điểm đã nhập và kết quả thử nghiệm sẽ được xóa khỏi phiên.")
    st.sidebar.button("Thoát chế độ khách", on_click=logout, width="stretch")
else:
    st.sidebar.caption("Đã đăng nhập: " + st.session_state.auth_user)
    st.sidebar.button("Đăng xuất", on_click=logout, width="stretch")


def header(title, description):
    hero(title, description, illustration=page=="Tổng quan")

def download_csv(label, df, file_name, key=None):
    st.download_button(label, data=csv_export(df), file_name=file_name,
                       mime="text/csv", key=key)


def show_charts(row, key_prefix="profile"):
    left, right = st.columns(2)
    with left:
        st.plotly_chart(group_bar(row), width="stretch", key=key_prefix+"_bar")
    with right:
        st.plotly_chart(group_radar(row), width="stretch", key=key_prefix+"_radar")


def result_table(frame):
    result = batch_with_missing(frame,model)
    tied = (result["so_mon_co_diem"] == 12) & (result[FEATURES].nunique(axis=1) == 1)
    result.loc[tied, "goi_y_theo_diem"] = "Chưa có hướng ưu tiên"
    result.loc[tied, "top_huong_theo_diem"] = "Bốn hướng đồng hạng"
    result["mo_hinh"] = result["so_mon_co_diem"].map(lambda n:model_name if n==12 else "Chưa dự đoán")
    return result


def show_ranking(row):
    st.markdown("**Xếp hạng hướng nghề nghiệp theo điểm nhóm**")
    st.caption("Điểm mỗi nhóm là trung bình ba môn trên thang 10. Các nhóm bằng điểm được xếp cùng hạng.")
    if row[FEATURES].max() == row[FEATURES].min():
        st.info("Bốn nhóm đồng điểm. Chưa có hướng ưu tiên theo điểm học tập.")
        return
    for item in rank_careers(row):
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            col1.markdown(f'**Hạng {item["hang"]} · {item["nghe_nghiep"]}**')
            col2.markdown(f'**{item["diem"]:.2f}/10**')
            st.progress(item["diem"] / 10)
            st.caption(f'{item["ten_nhom"]} · {ROADMAPS[item["nhom"]][0]}')


def show_prediction(row, prediction):
    if row.max() == row.min():
        st.caption("Bốn nhóm đồng điểm. Dự đoán dưới đây chỉ minh họa cách mô hình phân loại.")
    st.write(f"**{model_name}** · {prediction}")
    if prediction not in [CAREER_BY_GROUP[g] for g in strongest_groups(row)]:
        st.info("Mô hình học từ các mẫu mô phỏng nên có thể dự đoán khác với hướng có điểm cao nhất.")


def show_roadmap(group, scores):
    st.markdown(f"**{CAREER_BY_GROUP[group]}**")
    st.write(ROADMAPS[group][0])
    st.write("**Môn nên chú ý trong nhóm:** " + ", ".join(weakest_subjects(scores, group)))
    for i, step in enumerate(ROADMAPS[group][1], 1):
        st.markdown(f"**Bước {i}.** {step}")
    st.caption("Lộ trình gợi ý cố định theo nhóm kiến thức, không do mô hình AI sinh ra.")


def navigate(destination):
    st.session_state.nav = destination


def accuracy_summary():
    """Hiển thị kết quả thật từ metrics, không hard-code độ chính xác."""
    st.caption("Độ chính xác trên tập kiểm thử")
    entries = [(name, item["accuracy"]) for name,item in metrics["models"].items()]
    entries.append(("Quy tắc điểm cao nhất",metrics["baseline_accuracy"]))
    for name, value in entries:
        left, right = st.columns([3, 1.4])
        left.write(name)
        right.markdown(f"**{value:.2%}**")
        st.progress(float(value))
    st.caption("Kết quả trên dữ liệu mô phỏng chỉ dùng để so sánh các phương pháp.")


def home_page():
    header("Định hướng nghề nghiệp CNTT", "Từ điểm 12 môn học đến bốn nhóm năng lực và gợi ý thực hành.")
    left, right = st.columns([1.13, 1], gap="medium")
    with left:
        with st.container(border=True):
            section_label("Khám phá hồ sơ mẫu", "Chọn một tình huống để xem điểm hoặc nhập hồ sơ riêng.")
            case = st.selectbox("Tình huống", list(DEMO_NAMES), format_func=DEMO_NAMES.get, key="demo_case")
            sample = summarize(demo_scores(case))
            if sample["complete"]:
                row = pd.Series(sample["groups"], dtype=float)
                st.plotly_chart(group_bar(row), key="home_scores", config={"displayModeBar":False})
            else:
                st.info(f"Đã có điểm {sample['n']}/12 môn. Điểm 0 vẫn được tính. Hồ sơ thiếu môn sẽ tạm dừng dự đoán.")
            st.button("Áp dụng hồ sơ mẫu",on_click=apply_demo,args=(case,True),type="primary",width="stretch")
            st.caption("Áp dụng mẫu sẽ thay điểm đang nhập trong phiên này.")
    with right:
        with st.container(border=True):
            section_label("Phân tích điểm", "Xem năng lực cá nhân hoặc tải lên bảng điểm của cả lớp.")
            st.button("Mở hồ sơ cá nhân", key="home_core_0",on_click=navigate,args=("Hồ sơ năng lực",), width="stretch")
            st.button("Phân tích tệp CSV",key="home_core_1",on_click=navigate,args=("Phân tích danh sách",),width="stretch")
        with st.container(border=True):
            section_label("Kết quả thử nghiệm", f"{metrics['n_train']} hồ sơ huấn luyện · {metrics['n_test']} hồ sơ kiểm thử")
            accuracy_summary()
            a,b=st.columns(2)
            a.button("Huấn luyện", key="home_core_2", on_click=navigate,args=("Huấn luyện mô hình",),width="stretch")
            b.button("Xem đánh giá",key="home_core_3",on_click=navigate,args=("Đánh giá mô hình",),width="stretch")
    with st.expander("Nguồn dữ liệu và phạm vi đề tài"):
        st.write("600 bản ghi được tạo bằng NumPy, 150 mẫu mỗi nhãn mô phỏng. Nhãn được chọn trước khi sinh điểm; chưa kiểm chứng trên sinh viên thật.")
        data=pd.read_csv(DATA_PATH)
        st.dataframe(data.head(5),hide_index=True,width="stretch")
        download_csv("Tải dữ liệu huấn luyện (CSV)",data,"student_career_data.csv")



def apply_demo(case='software', open_profile=False):
    st.session_state.personal_scores = normalize_scores(demo_scores(case))
    st.session_state.personal_is_sample = True
    for code, value in st.session_state.personal_scores.items():
        st.session_state['score_' + code] = value
    if open_profile:
        navigate("Hồ sơ năng lực")


def blank_personal():
    st.session_state.personal_scores = dict.fromkeys(SCORE_COLUMNS)
    st.session_state.personal_is_sample = False
    for code in SCORE_COLUMNS:
        st.session_state['score_'+code] = None


def personal_page():
    header("Năng lực cá nhân", "Nhập điểm rồi chọn Phân tích kết quả để cập nhật nhận xét và biểu đồ.")
    form_col, result_col = st.columns([1.05,1.45],gap="medium")
    with form_col:
        with st.container(border=True):
            st.subheader("1. Nhập điểm học tập")
            a,b=st.columns(2)
            a.button("Dùng lại bộ điểm mẫu", on_click=apply_demo, width="stretch")
            b.button("Nhập hồ sơ trống", on_click=blank_personal, width="stretch")
            st.caption("Thang điểm 0–10. Để trống môn chưa học; điểm 0 là điểm hợp lệ. Mỗi nhóm gồm 3 môn trọng số bằng nhau.")
            with st.form("personal_form"):
                inputs = {}
                group_columns=st.columns(2)
                for i, (_, (name, _, courses)) in enumerate(GROUPS.items()):
                    with group_columns[i//2]:
                        st.markdown(f"**{i+1}. {name}**")
                        for code, subject in courses.items():
                            with st.container():
                                key = "score_" + code
                                # Khôi phục dữ liệu dưới dạng float hoặc None; tránh lỗi kiểu số của Streamlit.
                                value = st.session_state.get(key, st.session_state.personal_scores[code])
                                if key not in st.session_state or (value is not None and not isinstance(value,float)):
                                    st.session_state[key] = None if value is None else float(value)
                                inputs[code] = st.number_input(subject,min_value=0.0,max_value=10.0,value=None,step=0.1,format="%.2f",key=key)
                submitted = st.form_submit_button("Phân tích kết quả",type="primary",width="stretch")
            if submitted:
                try:
                    inputs = summarize(inputs)["scores"]
                except ValueError as err:
                    st.error(str(err)+" Đang giữ kết quả lần phân tích trước.")
                else:
                    unchanged = inputs == st.session_state.personal_scores
                    st.session_state.personal_is_sample = st.session_state.personal_is_sample and unchanged
                    st.session_state.personal_scores = inputs.copy()
    with result_col:
        with st.container(border=True):
            personal_results()


def personal_results():
    scores=st.session_state.personal_scores
    summary=summarize(scores)
    st.subheader("2. Kết quả phân tích năng lực")
    st.caption("HỒ SƠ MẪU · Không phải điểm cá nhân" if st.session_state.personal_is_sample else "HỒ SƠ CÁ NHÂN · Kết quả lần phân tích gần nhất")
    if not summary['complete']:
        show_partial(summary)
        return
    row=pd.Series(summary['groups'],index=FEATURES,dtype=float)
    best=strongest_groups(row)
    balanced = len(best) == len(FEATURES)
    render_summary(summary)
    a,b,c=st.columns(3)
    a.metric("Trung bình 12 môn",f"{summary['mean']:.2f}/10")
    b.metric("Điểm nhóm cao nhất",f"{row.max():.2f}/10")
    c.metric("Điểm nhóm thấp nhất",f"{row.min():.2f}/10")
    radar_tab, bar_tab = st.tabs(["Biểu đồ Radar", "Biểu đồ cột"])
    with radar_tab:
        st.plotly_chart(group_radar(row),width="stretch",key="personal_radar",config={"displayModeBar":False})
    with bar_tab:
        st.plotly_chart(group_bar(row),width="stretch",key="personal_bar",config={"displayModeBar":False})
    with st.expander("Xem công thức tính 4 đặc trưng"):
        for g,(name,_,courses) in GROUPS.items():
            formula=" + ".join(f"{scores[c]:.2f}" for c in courses)
            st.write(f"{name}: ({formula}) / 3 = {row[g]:.2f}")
        st.caption("Trung bình cộng của các môn đã chọn, không phải GPA theo tín chỉ.")
    st.divider()
    st.subheader("3. So sánh dự đoán")
    if not balanced:
        with st.expander("Xem xếp hạng 4 hướng nghề nghiệp"):
            show_ranking(row)
    else:
        st.caption("Khi bốn nhóm bằng điểm, hai dự đoán bên dưới chỉ dùng để minh họa thuật toán.")
    frame=pd.DataFrame([row],columns=FEATURES)
    predictions={name:str(m.predict(frame)[0]) for name,m in models.items()}

    for col,(name,pred) in zip(st.columns(2),predictions.items()):
        with col:
            with st.container(border=True):
                st.caption(name)
                st.markdown(f"**{pred}**")
    if len(set(predictions.values()))>1 or any(v not in [CAREER_BY_GROUP[g] for g in best] for v in predictions.values()):
        st.info("Các phương pháp có kết quả khác nhau. Mô hình học trên nhãn mô phỏng, còn xếp hạng dựa vào trung bình nhóm. Chưa có cơ sở thực tế để khẳng định phương pháp nào tư vấn đúng hơn.")
    chosen=st.selectbox("Chọn mô hình để xem giải thích",list(models),key="explain_model")
    explain_page_section(models,chosen,scores)
    if not balanced:
        st.markdown("**Lộ trình theo hướng có điểm cao nhất**")
        for g in best:
            with st.expander(CAREER_BY_GROUP[g], expanded=len(best) == 1):
                show_roadmap(g, scores)
    result=result_table(pd.DataFrame([scores]))
    # Tệp kết quả chứa cả hai dự đoán, đúng với nội dung đang hiển thị.
    result=result.drop(columns=['goi_y_mo_hinh','mo_hinh'])
    for name,pred in predictions.items(): result['du_doan_'+name.lower().replace(' ','_')]=pred
    download_csv("Tải kết quả phân tích (CSV)",result,"ket_qua_ca_nhan.csv")


def batch_page():
    header("Phân tích dữ liệu", "Khám phá bộ dữ liệu huấn luyện hoặc phân tích danh sách sinh viên từ CSV.")
    from ui.data_analysis import training_data_overview
    with st.expander("Khám phá 600 hồ sơ mô phỏng · phân bố điểm và tương quan 12 môn",expanded=False):
        training_data_overview(pd.read_csv(DATA_PATH))
    demo = pd.read_csv(SAMPLE_PATH, dtype={"ma_sinh_vien": str})
    st.subheader("1. Nhập danh sách điểm")
    st.download_button("Tải CSV minh họa 4 tình huống", SAMPLE_PATH.with_name("Demo_4_tinh_huong.csv").read_bytes(),
                       "Demo_4_tinh_huong.csv", "text/csv")
    with st.expander("Tải thêm dữ liệu mẫu và xem định dạng"):
        download_csv("Tải CSV mẫu 8 sinh viên", demo, "sample_students.csv")
        for filename in ("sample_students_partial.csv", "demo_cases.csv"):
            path=SAMPLE_PATH.with_name(filename)
            if path.is_file(): st.download_button(filename,path.read_bytes(),filename,"text/csv")
        st.caption("Giữ nguyên 12 tên cột điểm; có thể bổ sung cột mã sinh viên.")
    uploaded = st.file_uploader("Tải CSV UTF-8 (12 cột điểm, cho phép ô trống, mã sinh viên tùy chọn)", type=["csv"])
    try:
        if uploaded is not None:
            if uploaded.size > 5_000_000:
                raise ValueError("File vượt quá giới hạn 5 MB.")
            df = read_csv_file(uploaded.getvalue())
        else:
            df = demo
            st.caption("Đang dùng dữ liệu mẫu (mô phỏng).")
        if len(df) > 5000:
            raise ValueError("Tối đa 5.000 dòng mỗi lần phân tích.")
        result = result_table(df)
    except (ValueError, UnicodeError, pd.errors.ParserError, csv.Error) as err:
        st.error(f"Không thể phân tích: {err}")
        st.caption("Tải file mẫu và giữ nguyên tên 12 cột điểm. Điểm phải là số từ 0 đến 10 hoặc ô trống nếu chưa học.")
        return
    st.subheader("2. Thống kê kết quả")
    full=result[result.so_mon_co_diem==12]
    cols=st.columns(4)
    cols[0].metric("Số sinh viên",len(result))
    cols[1].metric("Đủ 12 điểm",len(full))
    cols[2].metric("Thiếu điểm",len(result)-len(full))
    cols[3].metric("TB hồ sơ đủ điểm",f"{full.diem_tb_12_mon.mean():.2f}/10" if not full.empty else "—")
    st.caption("Thống kê nhóm, dự đoán và tương quan chỉ dùng các hồ sơ đủ điểm; không tự điền điểm thiếu.")
    if not full.empty:
        left,right=st.columns(2)
        with left: st.plotly_chart(group_bar(full[FEATURES].mean()),width="stretch",key="batch_overview_bar")
        with right: st.plotly_chart(career_chart(full),width="stretch")
    else:
        st.info("Chưa có hồ sơ đủ 12 điểm để thống kê dự đoán.")
    st.subheader("3. Bảng kết quả")
    options = ["Tất cả", "Chưa đủ điểm"] + list(CAREER_BY_GROUP.values())
    f = st.selectbox("Lọc theo hướng dự đoán của mô hình", options)
    search = st.text_input("Tìm mã sinh viên")
    filtered = filter_results(result, f, search)
    st.caption(f"Hiển thị {len(filtered)} / {len(result)} dòng · {model_name}")
    names = {"nhan_xet":"Nhận xét học tập", "ma_sinh_vien":"Mã sinh viên", "diem_tb_12_mon":"TB môn có điểm", "so_mon_co_diem":"Số môn có điểm", **{f"so_mon_{g}": f"Số môn · {GROUP_NAMES[g]}" for g in FEATURES}, "nhom_noi_bat":"Nhóm nổi bật",
             "nhom_can_cai_thien":"Nhóm cần cải thiện", "goi_y_theo_diem":"Hướng điểm cao nhất",
             "goi_y_mo_hinh":"Mô hình dự đoán", "top_huong_theo_diem":"Xếp hạng theo điểm", "mo_hinh":"Mô hình", **GROUP_NAMES}
    primary = ["ma_sinh_vien","so_mon_co_diem","goi_y_theo_diem","goi_y_mo_hinh","nhan_xet"]
    ordered = primary + [col for col in filtered if col not in primary]
    st.dataframe(filtered[ordered].rename(columns=names), hide_index=True, width="stretch")
    left, right = st.columns(2)
    with left:
        download_csv("Xuất toàn bộ kết quả", result, "ket_qua_danh_sach.csv")
    with right:
        download_csv("Xuất kết quả đang lọc", filtered, "ket_qua_da_loc.csv")
    with st.expander("Xem chi tiết sinh viên", expanded=False):
        if filtered.empty:
            st.info("Không có sinh viên khớp bộ lọc.")
        else:
            # Dùng vị trí dòng để vẫn xử lý được mã sinh viên trùng nhau.
            idx = st.selectbox("Chọn sinh viên", filtered.index.tolist(),
                               format_func=lambda i: f"Dòng {i+1} · {result.loc[i, 'ma_sinh_vien']}")
            if result.loc[idx,"so_mon_co_diem"]==12:
                row = result.loc[idx, FEATURES].astype(float)
                render_summary(summarize({c:df.loc[idx,c] for c in SCORE_COLUMNS}))
                show_charts(row, "batch_detail")
                show_ranking(row)
                show_prediction(row, result.loc[idx, "goi_y_mo_hinh"])
            else:
                show_partial(summarize({c:df.loc[idx,c] for c in SCORE_COLUMNS}))
    with st.expander("Ma trận tương quan nhóm năng lực"):
        if len(full) >= 2 and (full[FEATURES].nunique() > 1).all():
            st.plotly_chart(correlation_chart(full), width="stretch")
            st.caption("Tương quan Pearson mô tả liên hệ tuyến tính, không chứng minh nhân quả.")
        else:
            st.info("Cần ít nhất hai dòng và điểm mỗi nhóm phải có biến thiên.")


def evaluation_page():
    header("Đánh giá mô hình", "So sánh Decision Tree, Random Forest và phương pháp chọn điểm nhóm cao nhất trên cùng tập kiểm thử.")
    st.subheader("1. Bộ dữ liệu và cách chia tập")
    cols = st.columns(3)
    cols[0].metric("Tổng số mẫu", metrics["n_total"])
    cols[1].metric("Huấn luyện (80%)", metrics["n_train"])
    cols[2].metric("Kiểm thử (20%)", metrics["n_test"])
    st.caption("600 mẫu mô phỏng; 4 nhãn, mỗi nhãn 150 mẫu. Mô hình nhận 4 điểm trung bình nhóm; không nhận mã sinh viên.")
    with st.expander("Xem dữ liệu và tải CSV huấn luyện"):
        data=pd.read_csv(DATA_PATH)
        st.dataframe(data.head(20),hide_index=True,width="stretch")
        download_csv("Tải bộ dữ liệu",data,"student_career_data.csv")
    st.subheader("2. So sánh độ chính xác")
    rows = [{"Phương pháp": name, "Accuracy": item["accuracy"],
             "Số dự đoán đúng": sum(item["confusion_matrix"][i][i] for i in range(len(metrics["labels"]))),
             "Số mẫu test": metrics["n_test"]} for name, item in metrics["models"].items()]
    rows.append({"Phương pháp":"Quy tắc điểm cao nhất", "Accuracy":metrics["baseline_accuracy"],
                 "Số dự đoán đúng": round(metrics["baseline_accuracy"]*metrics["n_test"]), "Số mẫu test":metrics["n_test"]})
    table = pd.DataFrame(rows)
    fig = px.bar(table, x="Accuracy", y="Phương pháp", orientation="h", text_auto=".2%", color="Phương pháp", color_discrete_sequence=["#2563eb","#0e7490","#64748b"])
    fig.update_layout(showlegend=False, height=280, margin=dict(l=0,r=20,t=15,b=0), xaxis=dict(range=[0,1], tickformat=".0%"))
    st.plotly_chart(fig, width="stretch")
    st.caption("Accuracy = số mẫu dự đoán đúng / số mẫu kiểm thử. Chia phân tầng, random_state = 42. Khi đồng điểm, quy tắc chọn nhóm xuất hiện trước để tính Accuracy.")
    st.dataframe(table.style.format({"Accuracy":"{:.2%}"}),hide_index=True,width="stretch")
    best = max(rows, key=lambda r: r["Accuracy"])
    st.info(f'Kết quả cao nhất trên tập kiểm thử này: {best["Phương pháp"]} ({best["Accuracy"]:.2%}). Không đồng nghĩa tư vấn nghề nghiệp tốt nhất trong thực tế.')
    st.subheader(f"3. Chi tiết · {model_name}")
    item = metrics["models"][model_name]
    left, right = st.columns([3,2])
    with left:
        st.plotly_chart(confusion_chart(item["confusion_matrix"]), width="stretch")
        st.caption("Hàng: nhãn mô phỏng. Cột: dự đoán. Đường chéo là số dự đoán đúng.")
    with right:
        importance = pd.Series({GROUP_NAMES[g]: v for g, v in item["feature_importance"].items()})
        st.write("**Mức độ quan trọng của đặc trưng**")
        st.bar_chart(importance)
        st.caption("Đóng góp vào việc chia nút, không phải quan hệ nhân quả.")
    report = item["classification_report"]
    classes = metrics["labels"] + ["macro avg", "weighted avg"]
    report_table = pd.DataFrame({label: report[label] for label in classes}).T
    st.markdown("**Báo cáo phân loại (Classification Report)**")
    st.dataframe(report_table.round(3), width="stretch")
    st.caption("Precision: tỷ lệ dự đoán đúng trong các mẫu được gán nhãn. Recall: tỷ lệ tìm đúng trong các mẫu thực sự thuộc nhãn mô phỏng. F1: trung bình điều hòa của precision và recall.")
    with st.expander("Quy tắc Decision Tree (3 mức đầu)"):
        st.code(export_text(models["Decision Tree"], feature_names=FEATURES, max_depth=3), language="text")
    with st.expander("Đánh giá bổ sung: kiểm định chéo, chất lượng dữ liệu và cây quyết định"):
        evaluation_extras(metrics,models)
    st.warning("Nhãn nghề nghiệp được tạo giả lập trước khi sinh điểm. Kết quả chỉ đo khả năng tái hiện nhãn mô phỏng, chưa kiểm chứng trên sinh viên thật.")
    download_csv("Xuất bảng Accuracy", table, "so_sanh_mo_hinh.csv")


{ "Tổng quan": home_page, "Hồ sơ năng lực": personal_page,
  "Phân tích danh sách": batch_page, "Huấn luyện mô hình": training_page, "Đánh giá mô hình": evaluation_page }[page]()
