"""Thực nghiệm chỉ trên tập train: không thay mô hình chính, không dùng test để chọn tham số."""
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score
from core.preprocessing import baseline_predictions
from ml.train_model import valid_training_data, SEED


def training_partition(data):
    X, y = valid_training_data(data)
    X_train, _, y_train, _ = train_test_split(X, y, test_size=.2, random_state=SEED, stratify=y)
    return X_train, y_train


def experiment(data, algorithm, depth, trees=100):
    if depth is not None and (type(depth) is not int or not 2 <= depth <= 15):
        raise ValueError('Độ sâu phải từ 2 đến 15 hoặc None.')
    if algorithm == 'Decision Tree':
        model = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=4, random_state=SEED)
    elif algorithm == 'Random Forest':
        if type(trees) is not int or not 10 <= trees <= 200:
            raise ValueError('Số cây phải từ 10 đến 200.')
        model = RandomForestClassifier(n_estimators=trees, max_depth=depth, min_samples_leaf=2, random_state=SEED)
    else:
        raise ValueError('Thuật toán không hợp lệ.')
    X, y = training_partition(data)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    scores = cross_val_score(model, X, y, cv=cv, scoring='accuracy', n_jobs=1)
    baseline = [accuracy_score(y.iloc[val], baseline_predictions(X.iloc[val])) for _, val in cv.split(X,y)]
    model.fit(X, y)
    train = float(model.score(X,y))
    result = {'algorithm':algorithm, 'depth':depth, 'trees':trees if algorithm=='Random Forest' else None,
              'n_train':len(X), 'train':train, 'cv':float(scores.mean()), 'std':float(scores.std()),
              'folds':scores.tolist(), 'gap':train-float(scores.mean()), 'baseline':float(pd.Series(baseline).mean())}
    return model, result


def compare_configs(data, algorithm):
    configs = [(d,100) for d in (3,6,10,None)] if algorithm=='Decision Tree' else [(8,n) for n in (50,100,200)]
    rows=[]
    for depth, trees in configs:
        _, result = experiment(data, algorithm, depth, trees)
        label = f'Độ sâu {depth}' if depth is not None else 'Không giới hạn độ sâu'
        if algorithm=='Random Forest': label=f'{trees} cây · sâu 8'
        rows.append({'Cấu hình':label, 'Train':result['train'], 'CV trung bình':result['cv'],
                     'CV độ lệch chuẩn':result['std'], 'Train − CV':result['gap']})
    return pd.DataFrame(rows)
