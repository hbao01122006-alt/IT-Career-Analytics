"""Các tình huống minh họa xác định trước. Không phải hồ sơ sinh viên thực."""
from pathlib import Path
import pandas as pd
from core.preprocessing import EXAMPLE, FEATURES, GROUPS, SCORE_COLUMNS, csv_export

DEMO_NAMES = {
    'software': '01 · Thế mạnh lập trình (mẫu mặc định)',
    'web': '02 · Thế mạnh Web và CSDL',
    'ai': '03 · Thế mạnh AI và dữ liệu',
    'network': '04 · Thế mạnh mạng và bảo mật',
    'tie': '05 · Bốn nhóm đồng điểm',
    'partial': '06 · Chưa học một số môn, có điểm 0',
}


def demo_scores(case='software'):
    if case == 'software':
        return {c: float(v) for c, v in EXAMPLE.items()}
    if case == 'tie':
        return dict.fromkeys(SCORE_COLUMNS, 7.5)
    if case == 'partial':
        return {**demo_scores('software'), 'oop': 0.0, 'tri_tue_nhan_tao': None,
                'hoc_may': None, 'an_toan_thong_tin': None}
    groups = {'web': 'web_csdl', 'ai': 'ai_data', 'network': 'mang_bao_mat'}
    if case not in groups:
        raise ValueError('Kịch bản demo không hợp lệ.')
    scores = dict(zip(SCORE_COLUMNS, [6.5, 6.7, 6.4, 6.8, 6.5, 7.0, 6.2, 6.6, 6.4, 6.1, 6.5, 6.2]))
    scores.update(dict(zip(GROUPS[groups[case]][2], [9.0, 8.8, 8.9])))
    return scores


def demo_frame():
    return pd.DataFrame([{'ma_sinh_vien': f'DEMO{i:02d}', **demo_scores(case)}
                         for i, case in enumerate(DEMO_NAMES, 1)])


def write_demo_csv(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(csv_export(demo_frame()))
    return path


if __name__ == '__main__':
    print(write_demo_csv(Path(__file__).resolve().parents[1] / 'data' / 'demo_cases.csv'))
