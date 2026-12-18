"""Kiểm tra tự động phần lõi, không dùng mạng hoặc đọc hồ sơ riêng."""
import argparse
from importlib import import_module
from pathlib import Path
import sys


def verify(core_only=False):
    print('IT Career Analytics - Core Edition diagnostics', flush=True)
    print('Python:', sys.version.split()[0])
    packages = ['pandas', 'numpy', 'sklearn', 'plotly', 'joblib']
    if not core_only:
        packages.append('streamlit')
    for name in packages:
        package = import_module(name)
        print(f'{name}: {getattr(package, "__version__", "OK")}')
    from ml.generate_data import DATA_PATH, SAMPLE_PATH
    from ml.train_model import load_models, cache_valid, valid_training_data, SEED
    from core.preprocessing import FEATURES, CAREERS, SCORE_COLUMNS, read_csv_file
    from core.demo_profiles import DEMO_NAMES, demo_scores
    from core.profile_tools import summarize, batch_with_missing, prediction_details
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, confusion_matrix
    from ui.charts import group_bar, group_radar
    import pandas as pd
    from core.preprocessing import baseline_predictions

    root = Path(__file__).resolve().parents[1]
    for path in [DATA_PATH, SAMPLE_PATH, root / 'data/demo_cases.csv', root / 'data/sample_students_partial.csv']:
        if not path.is_file():
            raise RuntimeError(f'Missing data file: {path.name}')
    data = pd.read_csv(DATA_PATH)
    X, y = valid_training_data(data)
    models, metrics = load_models()
    if not cache_valid(metrics):
        raise RuntimeError('Model and training data are not synchronized.')
    _, X_test, _, y_test = train_test_split(X, y, test_size=.2, random_state=SEED, stratify=y)
    for name, model in models.items():
        pred = model.predict(X_test)
        if confusion_matrix(y_test, pred, labels=CAREERS).tolist() != metrics['models'][name]['confusion_matrix']:
            raise RuntimeError(f'Confusion matrix mismatch: {name}')
        actual = accuracy_score(y_test, pred)
        if abs(actual - metrics['models'][name]['accuracy']) > 1e-10:
            raise RuntimeError(f'Accuracy mismatch: {name}')
        print(f'{name}: {actual:.2%} (verified on held-out data)')
    baseline = accuracy_score(y_test, baseline_predictions(X_test))
    if abs(baseline - metrics['baseline_accuracy']) > 1e-10:
        raise RuntimeError('Baseline accuracy mismatch.')
    print(f'Highest-score rule: {baseline:.2%}')
    print(f'Data: {len(data)} synthetic rows. Model files and data hashes: OK.')
    frame = read_csv_file((root / 'data/demo_cases.csv').read_bytes())
    for name, model in models.items():
        results = batch_with_missing(frame, model)
        if len(results) != len(DEMO_NAMES) or sum(results.so_mon_co_diem == 12) != 5:
            raise RuntimeError(f'Demo data mismatch: {name}')
        for case in DEMO_NAMES:
            summary = summarize(demo_scores(case))
            if summary['complete']:
                prediction_details(model, demo_scores(case))
    row = pd.Series(summarize(demo_scores('software'))['groups'])
    group_bar(row).to_json()
    group_radar(row).to_json()
    print('Demo cases, missing grades, both models, charts: OK.')
    print('PASS: core diagnostics. Browser layout is not tested by this command.')
    if core_only:
        print('Streamlit import intentionally skipped (--core-only).')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--core-only', action='store_true')
    args = parser.parse_args()
    try:
        sys.exit(verify(args.core_only))
    except Exception as exc:
        print(f'FAIL: {type(exc).__name__}: {exc}', file=sys.stderr)
        sys.exit(1)
