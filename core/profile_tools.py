"""Xử lý hồ sơ, điểm thiếu và giải thích hai mô hình."""
import math
from core.feedback import feedback_text
import pandas as pd
from core.preprocessing import GROUPS, FEATURES, SCORE_COLUMNS, SUBJECTS, GROUP_NAMES, group_scores, analyze_students


def normalize_scores(scores):
    """None/rỗng/NaN = chưa học. Số 0 là điểm hợp lệ; giá trị khác sai phải báo lỗi."""
    if not isinstance(scores, dict) or set(scores) != set(SCORE_COLUMNS):
        raise ValueError('Hồ sơ phải có đủ 12 trường môn học.')
    result = {}
    for code in SCORE_COLUMNS:
        v = scores[code]
        if v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, float) and math.isnan(v)):
            result[code] = None
            continue
        try:
            if isinstance(v, bool):
                raise ValueError
            x = float(v)
            if not math.isfinite(x) or not 0 <= x <= 10:
                raise ValueError
        except (ValueError, TypeError, OverflowError):
            raise ValueError(f'{SUBJECTS[code]}: nhập điểm từ 0 đến 10 hoặc để trống.') from None
        result[code] = x
    return result


def summarize(scores, exact=True):
    clean = normalize_scores(scores)
    groups, counts = {}, {}
    for g, (_, _, courses) in GROUPS.items():
        values = [clean[c] for c in courses if clean[c] is not None]
        counts[g] = len(values)
        groups[g] = round(sum(values)/len(values), 2) if values else None
    values = [v for v in clean.values() if v is not None]
    if len(values)==12 and exact:
        groups = group_scores(pd.DataFrame([clean])).iloc[0].to_dict()
    return {'scores': clean, 'groups': groups, 'counts': counts, 'n': len(values),
            'complete': len(values) == 12, 'mean': round(sum(values)/len(values),2) if values else None}


def prediction_details(model, scores):
    s = summarize(scores)
    if not s['complete']:
        raise ValueError('Cần đủ 12 điểm để dùng mô hình đã huấn luyện.')
    row = pd.DataFrame([s['groups']], columns=FEATURES)
    prediction = str(model.predict(row)[0])
    probabilities = {str(c): float(p) for c,p in zip(model.classes_,model.predict_proba(row)[0])}
    return prediction, probabilities


def tree_path(tree, scores):
    """Đường đi thực sự của Decision Tree đã fit (ngưỡng float32 như sklearn)."""
    s = summarize(scores)
    if not s['complete']:
        raise ValueError('Cần đủ 12 điểm để giải thích dự đoán.')
    row = pd.DataFrame([s['groups']], columns=FEATURES)
    nodes = tree.decision_path(row).indices.tolist()
    leaf = int(tree.apply(row)[0])
    out = []
    for index in nodes:
        if index == leaf:
            continue
        feature = FEATURES[tree.tree_.feature[index]]
        threshold = float(tree.tree_.threshold[index])
        # Dùng tập nút thực tế, không tự suy luận từ ngưỡng đã làm tròn.
        left = int(tree.tree_.children_left[index]) in nodes
        out.append({'nut': int(index), 'nhom': GROUP_NAMES[feature], 'diem': s['groups'][feature],
                    'phep_so_sanh': '<=' if left else '>', 'nguong': threshold})
    return {'steps': out, 'leaf': leaf, 'prediction': str(tree.predict(row)[0]),
            'leaf_samples': int(tree.tree_.n_node_samples[leaf])}


def forest_votes(forest, scores):
    """Tỷ lệ biểu quyết theo nhãn thắng của từng cây, khác predict_proba trung bình."""
    s=summarize(scores)
    if not s['complete']:
        raise ValueError('Cần đủ 12 điểm để giải thích dự đoán.')
    row=pd.DataFrame([s['groups']],columns=FEATURES)
    values=row.to_numpy()
    counts={str(c):0 for c in forest.classes_}
    for tree in forest.estimators_:
        # RandomForest của sklearn huấn luyện các cây với nhãn đã mã hóa.
        index=int(tree.predict(values)[0])
        counts[str(forest.classes_[index])]+=1
    return counts


def batch_with_missing(df,model):
    """CSV có thể trống từng ô. Kiểm tra toàn bộ trước; ML chỉ chạy với dòng đủ 12 điểm."""
    if df.empty or not df.columns.is_unique or any(c not in df.columns for c in SCORE_COLUMNS):
        raise ValueError('CSV cần có dữ liệu và đủ 12 cột điểm, không trùng tên.')
    records=[]
    summaries=[]
    for i,(_,row) in enumerate(df.iterrows()):
        try:
            summary=summarize({c:row[c] for c in SCORE_COLUMNS},exact=False)
        except ValueError as err:
            raise ValueError(f'Dòng dữ liệu {i+1}: {err}') from None
        summaries.append(summary)
        records.append({'ma_sinh_vien':str(row['ma_sinh_vien']) if 'ma_sinh_vien' in df else f'SV{i+1:03d}',
                        **summary['groups'],'so_mon_co_diem':summary['n'],'diem_tb_12_mon':summary['mean'],
                        **{f'so_mon_{g}':summary['counts'][g] for g in FEATURES},
                        'nhom_noi_bat':'Chưa đủ điểm','nhom_can_cai_thien':'Chưa đủ điểm',
                        'goi_y_theo_diem':'Chưa đủ điểm','goi_y_mo_hinh':'Chưa đủ điểm','top_huong_theo_diem':'Chưa đủ điểm'})
    result=pd.DataFrame(records,index=df.index)
    full=result['so_mon_co_diem']==12
    if full.any():
        complete=analyze_students(df.loc[full],model)
        from core.career import ranking_export
        complete['top_huong_theo_diem']=ranking_export(complete[FEATURES])
        for col in FEATURES+['diem_tb_12_mon','nhom_noi_bat','nhom_can_cai_thien','goi_y_theo_diem','goi_y_mo_hinh','top_huong_theo_diem']:
            result.loc[full,col]=complete[col]
    # Dùng đúng số đã làm tròn trong bảng để nhận xét khớp với trang cá nhân.
    for summary, groups in zip(summaries, result[FEATURES].to_dict("records")):
        summary["groups"] = groups
    result["nhan_xet"] = [feedback_text(summary) for summary in summaries]
    return result
