"""Huan luyen 2 mo hinh va danh gia tren cung tap kiem thu 20%."""
import hashlib
import json
import os
import pickle
import tempfile
from pathlib import Path
import joblib
import pandas as pd
import sklearn
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from core.preprocessing import FEATURES, CAREERS, SCORE_COLUMNS, group_scores, baseline_predictions
from ml.generate_data import DATA_PATH, generate_data

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"
METRICS_PATH = MODEL_DIR / "metrics.json"
MODEL_FILES = {"Decision Tree": "decision_tree.pkl", "Random Forest": "random_forest.pkl"}
SEED = 42


def file_sha256(path):
    """Dấu vân tay để phát hiện thay đổi vô tình của file dữ liệu/mô hình."""
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            h.update(block)
    return h.hexdigest()


def model_bundle_signature():
    """Cache key for UI: changes in data, metrics or model files trigger revalidation."""
    paths = [DATA_PATH, METRICS_PATH] + [MODEL_DIR / f for f in MODEL_FILES.values()]
    return tuple(file_sha256(path) if path.is_file() else 'missing' for path in paths)


def atomic_write(path, writer):
    """Ghi file tạm cùng thư mục; chỉ thay bản cũ sau khi ghi thành công."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.' + path.name + '-', dir=path.parent)
    os.close(fd)
    try:
        writer(Path(tmp))
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def valid_training_data(df):
    required = {'ma_sinh_vien', 'dinh_huong_gia_lap', *SCORE_COLUMNS}
    if not required.issubset(df.columns):
        raise ValueError('CSV huấn luyện thiếu cột điểm, mã mẫu hoặc nhãn mô phỏng.')
    ids = df['ma_sinh_vien'].astype(str).str.strip()
    if df['ma_sinh_vien'].isna().any() or ids.eq('').any() or ids.duplicated().any():
        raise ValueError('Mã mẫu huấn luyện phải có giá trị và không trùng nhau.')
    y = df['dinh_huong_gia_lap']
    if y.isna().any() or set(y) != set(CAREERS) or y.value_counts().min() < 10:
        raise ValueError('Dữ liệu huấn luyện cần đủ 4 nhãn mô phỏng, ít nhất 10 mẫu/nhãn.')
    return group_scores(df)[FEATURES], y


def train_models():
    if not DATA_PATH.exists():
        generate_data()
    df = pd.read_csv(DATA_PATH)
    X, y = valid_training_data(df)
    data_digest = file_sha256(DATA_PATH)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )
    models = {
        "Decision Tree": DecisionTreeClassifier(max_depth=6, min_samples_leaf=4, random_state=SEED),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=8,
                                               min_samples_leaf=2, random_state=SEED),
    }
    metrics = {
        "evaluation_version": 5, "data_kind": "synthetic", "sklearn_version": sklearn.__version__,
        "data_sha256": data_digest, "model_sha256": {},
        "n_total": len(df), "n_train": len(X_train), "n_test": len(X_test),
        "labels": CAREERS, "features": FEATURES, "seed": SEED,
        "baseline_accuracy": float(accuracy_score(y_test, baseline_predictions(X_test))),
        "models": {},
        "data_audit": {"class_counts": {str(k):int(v) for k,v in y.value_counts().items()},
                       "missing_cells": int(df[SCORE_COLUMNS].isna().sum().sum()),
                       "duplicate_score_rows": int(df.duplicated(subset=SCORE_COLUMNS).sum()),
                       "unique_student_codes": int(df["ma_sinh_vien"].nunique())},
    }
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    # Cross-validation chỉ trên 480 mẫu train; giữ nguyên 120 mẫu test độc lập.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    baseline_folds = [float(accuracy_score(y_train.iloc[val], baseline_predictions(X_train.iloc[val])))
                      for _, val in cv.split(X_train, y_train)]
    metrics["baseline_cv_scores"] = baseline_folds
    for name, model in models.items():
        folds = cross_val_score(model, X_train, y_train, cv=cv, scoring="accuracy", n_jobs=1)
        model.fit(X_train, y_train)
        predicted = model.predict(X_test)
        metrics["models"][name] = {
            "accuracy": float(accuracy_score(y_test, predicted)),
            "train_accuracy": float(accuracy_score(y_train, model.predict(X_train))),
            "cv_scores": folds.tolist(), "cv_mean": float(folds.mean()), "cv_std": float(folds.std()),
            "confusion_matrix": confusion_matrix(y_test, predicted, labels=CAREERS).tolist(),
            "classification_report": classification_report(y_test, predicted, labels=CAREERS,
                                                             output_dict=True, zero_division=0),
            "feature_importance": dict(zip(FEATURES, model.feature_importances_.tolist())),
        }
        path = MODEL_DIR / MODEL_FILES[name]
        atomic_write(path, lambda tmp: joblib.dump(model, tmp))
        metrics['model_sha256'][name] = file_sha256(path)
    atomic_write(METRICS_PATH, lambda tmp: tmp.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding='utf-8'))
    return models, metrics


def metrics_complete(metrics):
    """Reject incomplete/corrupt evaluation metadata before loading a model."""
    try:
        if not isinstance(metrics, dict):
            return False
        n, train, test = (metrics[k] for k in ('n_total','n_train','n_test'))
        if not all(type(v) is int and v > 0 for v in (n,train,test)) or train+test != n:
            return False
        def probability(x):
            return type(x) in (int,float) and 0 <= x <= 1
        def folds_ok(x):
            return isinstance(x,list) and len(x)==5 and all(probability(v) for v in x)
        if not probability(metrics['baseline_accuracy']) or not folds_ok(metrics['baseline_cv_scores']):
            return False
        audit=metrics['data_audit']
        if set(audit['class_counts']) != set(CAREERS) or sum(audit['class_counts'].values()) != n:
            return False
        if any(type(audit[k]) is not int or audit[k]<0 for k in ('missing_cells','duplicate_score_rows','unique_student_codes')):
            return False
        for name in MODEL_FILES:
            item=metrics['models'][name]
            if not all(probability(item[k]) for k in ('accuracy','train_accuracy','cv_mean','cv_std')) or not folds_ok(item['cv_scores']):
                return False
            matrix=item['confusion_matrix']
            if len(matrix)!=len(CAREERS) or any(len(row)!=len(CAREERS) for row in matrix):
                return False
            if any(type(v) is not int or v<0 for row in matrix for v in row) or sum(map(sum,matrix))!=test:
                return False
            if abs(sum(matrix[i][i] for i in range(len(CAREERS)))/test-item['accuracy'])>1e-9:
                return False
            if set(item['feature_importance']) != set(FEATURES) or not all(probability(v) for v in item['feature_importance'].values()):
                return False
            report=item['classification_report']
            for label in CAREERS+['macro avg','weighted avg']:
                if not all(probability(report[label][k]) for k in ('precision','recall','f1-score')) or report[label]['support']<0:
                    return False
        return True
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, OverflowError):
        return False


def cache_valid(metrics):
    """Chỉ dùng cache đúng dữ liệu, thư viện và đủ file đã tạo nội bộ."""
    return (isinstance(metrics, dict)
            and metrics.get('sklearn_version') == sklearn.__version__
            and metrics.get('evaluation_version') == 5
            and metrics_complete(metrics)
            and metrics.get('features') == FEATURES
            and metrics.get('labels') == CAREERS
            and DATA_PATH.is_file()
            and metrics.get('data_sha256') == file_sha256(DATA_PATH)
            and isinstance(metrics.get('models'), dict)
            and set(metrics['models']) == set(MODEL_FILES)
            and isinstance(metrics.get('model_sha256'), dict)
            and all((MODEL_DIR / f).is_file()
                    and metrics['model_sha256'].get(name) == file_sha256(MODEL_DIR / f)
                    for name, f in MODEL_FILES.items()))


def load_models():
    # Chỉ đọc model đi kèm do chính train_model.py tạo. Không tải pickle từ bên ngoài.
    # SHA-256 phát hiện hỏng/thay đổi vô tình; không xác thực nguồn của pickle lạ.
    if METRICS_PATH.is_file():
        try:
            metrics = json.loads(METRICS_PATH.read_text(encoding='utf-8'))
            if cache_valid(metrics):
                models = {name: joblib.load(MODEL_DIR / f) for name, f in MODEL_FILES.items()}
                return models, metrics
        except (OSError, ValueError, TypeError, EOFError, ImportError, AttributeError, pickle.UnpicklingError):
            pass
    return train_models()


if __name__ == "__main__":
    _, results = train_models()
    print(f"Train: {results['n_train']} | Test: {results['n_test']}")
    for name, item in results["models"].items():
        print(f"{name}: {item['accuracy']:.2%}")
    print(f"Highest-score rule: {results['baseline_accuracy']:.2%}")
