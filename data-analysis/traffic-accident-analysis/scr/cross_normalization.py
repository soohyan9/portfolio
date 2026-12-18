# -*- coding: utf-8 -*-
"""
교통사고 시간대 × 기상 / 노면 Cross-Normalization 분석 (최종 보완본)
- 기타/불명, 해빙, 침수 및 하단 주석 행 자동 제외
- 전체 합계(Grand Total) 및 기대빈도 정상 반영
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

BASE_DIR = Path(__file__).resolve().parent if '__file__' in locals() else Path.cwd()
OUTPUT_DIR = BASE_DIR / "result"
OUTPUT_DIR.mkdir(exist_ok=True)

INPUTS = {
    "기상": BASE_DIR / "기상상태x시간대별_5년.xlsx",
    "노면": BASE_DIR / "노면상태x시간대별_5년.xlsx",
}

plt.rc('font', family='NanumGothic')
plt.rcParams['axes.unicode_minus'] = False


def read_accident_table(file_path: Path, expected_dimension: str):
    """엑셀 파일을 읽고 상태별 시간대 사고 건수 데이터를 안전하게 추출한다."""
    if not file_path.exists():
        raise FileNotFoundError(f"입력 파일을 찾을 수 없습니다: {file_path.name}")

    raw = pd.read_excel(file_path)
    dimension_col = raw.columns[0]
    
    # 1. '합계' 행 제거
    df = raw[raw[dimension_col].astype(str).str.strip() != "합계"].copy()
    df[dimension_col] = df[dimension_col].astype(str).str.strip()
    
    # 2. 기타 / 불명 / 해빙 / 침수 및 하단 주석 행("주)") 자동 제외 필터링
    df = df[~df[dimension_col].astype(str).str.contains("기타|불명|해빙|침수|주\)", na=False)]
    
    # NaN이나 빈 문자열 행 제거
    df = df[df[dimension_col].notna() & (df[dimension_col] != "nan") & (df[dimension_col] != "")]

    time_cols = [c for c in df.columns if c != dimension_col]
    
    counts = df.set_index(dimension_col)[time_cols].apply(
        pd.to_numeric, errors="coerce"
    ).fillna(0)

    counts = counts.astype(float)
    counts.index.name = expected_dimension
    counts.columns.name = "시간대"

    # 필터링된 순수 데이터들만의 총합 (Grand Total) 계산
    grand_total = float(counts.to_numpy().sum())
    if grand_total <= 0:
        raise ValueError(f"{file_path.name}: 전체 사고 건수가 올바르지 않습니다.")

    time_totals = counts.sum(axis=0).astype(float)
    return counts, grand_total, time_totals


def calculate_cross_normalization(counts: pd.DataFrame, grand_total: float):
    category_totals = counts.sum(axis=1)
    time_totals = counts.sum(axis=0)

    expected = np.outer(category_totals, time_totals) / grand_total
    expected = pd.DataFrame(expected, index=counts.index, columns=counts.columns)

    risk_index = counts.divide(expected.where(expected > 0))
    return risk_index, expected


def save_heatmap(risk_index: pd.DataFrame, counts: pd.DataFrame, title: str, output_path: Path):
    values = risk_index.to_numpy(dtype=float)
    finite_values = values[np.isfinite(values)]
    vmax = max(float(finite_values.max()) if finite_values.size else 1.0, 1.01)

    fig_width = max(12, 0.95 * len(risk_index.columns) + 4)
    fig_height = max(5.5, 0.65 * len(risk_index.index) + 2.5)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    norm = TwoSlopeNorm(vmin=0, vcenter=1, vmax=vmax)
    image = ax.imshow(values, cmap="RdYlGn_r", norm=norm, aspect="auto")

    ax.set_xticks(np.arange(len(risk_index.columns)))
    ax.set_xticklabels(risk_index.columns, rotation=35, ha="right")
    ax.set_yticks(np.arange(len(risk_index.index)))
    ax.set_yticklabels(risk_index.index)

    ax.set_xlabel("시간대")
    ax.set_ylabel("상태")
    ax.set_title(title, fontsize=15, pad=16, weight="bold")

    for i in range(risk_index.shape[0]):
        for j in range(risk_index.shape[1]):
            ri = risk_index.iloc[i, j]
            n = counts.iloc[i, j]
            label = f"{ri:.2f}\n(n={n:,.0f})" if pd.notna(ri) else "N/A"
            color = "white" if (pd.notna(ri) and ri >= (vmax * 0.58)) else "black"
            ax.text(j, i, label, ha="center", va="center", fontsize=8, color=color)

    cbar = fig.colorbar(image, ax=ax, pad=0.02)
    cbar.set_label("Risk Index (관측 빈도 / 독립성 가정하 기대 빈도)")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(output_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def save_line_chart(risk_index: pd.DataFrame, title: str, output_path: Path, is_log: bool = False):
    fig, ax = plt.subplots(figsize=(13, 6.5))
    x = np.arange(len(risk_index.columns))

    for category in risk_index.index:
        ax.plot(x, risk_index.loc[category].values, marker="o", linewidth=2, markersize=5, label=str(category))

    ax.axhline(1, color="gray", linestyle="--", linewidth=1.4, label="전체 평균 기준 (RI=1)")
    ax.set_xticks(x)
    ax.set_xticklabels(risk_index.columns, rotation=30, ha="right")
    ax.set_xlabel("시간대")

    if is_log:
        ax.set_yscale('log')
        ax.set_ylabel("Risk Index (Log Scale)")
    else:
        ax.set_ylabel("Risk Index")
        ax.set_ylim(bottom=0)

    ax.set_title(title, fontsize=15, pad=14, weight="bold")
    ax.grid(axis="y", alpha=0.25, which="both" if is_log else "major")
    ax.legend(title="상태", bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.tight_layout(rect=[0, 0.04, 0.83, 1])
    fig.savefig(output_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    results = {}
    for dimension, file_path in INPUTS.items():
        counts, grand_total, _ = read_accident_table(file_path, dimension)
        risk_index, expected = calculate_cross_normalization(counts, grand_total)

        results[dimension] = {"counts": counts, "risk_index": risk_index, "expected": expected, "grand_total": grand_total}

        save_heatmap(risk_index, counts, f"시간대 × {dimension} 상태 Risk Index 히트맵", OUTPUT_DIR / f"{dimension}_RiskIndex_히트맵.png")
        save_line_chart(risk_index, f"시간대별 {dimension} 상태 Risk Index 변화", OUTPUT_DIR / f"{dimension}_RiskIndex_꺾은선.png", is_log=False)

        if dimension == "기상":
            save_line_chart(risk_index, f"시간대별 {dimension} 상태 Risk Index 변화 (로그 스케일)", OUTPUT_DIR / f"{dimension}_RiskIndex_꺾은선_로그.png", is_log=True)

    output_excel = OUTPUT_DIR / "CrossNormalization_집계결과.xlsx"
    with pd.ExcelWriter(output_excel, engine="openpyxl") as writer:
        for dimension, data in results.items():
            data["counts"].to_excel(writer, sheet_name=f"{dimension}_사고건수")
            data["expected"].to_excel(writer, sheet_name=f"{dimension}_기대빈도")
            data["risk_index"].to_excel(writer, sheet_name=f"{dimension}_RiskIndex_히트맵지수")

    print("모든 분석 및 시각화 완료!")

if __name__ == "__main__":
    main()