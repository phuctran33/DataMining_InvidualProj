"""Hàm thống kê EDA; không sửa DataFrame đầu vào hoặc fit pipeline học máy."""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests


def format_p_value(value: float) -> str:
    """Giữ p-value số ở bảng gốc; không diễn giải số 0 do underflow là xác suất 0."""
    if not np.isfinite(value):
        return "Không xác định"
    if value == 0:
        return "Underflow (xem log10_p hoặc cận đã tính)"
    return f"{value:.3e}" if value < 0.001 else f"{value:.4f}"


def descriptive_statistics(frame: pd.DataFrame) -> pd.DataFrame:
    """Thống kê trên các giá trị hữu hạn; phương sai/độ lệch chuẩn mẫu (ddof=1)."""
    rows = []
    for column in frame.select_dtypes(include="number"):
        values = frame[column].replace([np.inf, -np.inf], np.nan).dropna()
        modes = values.mode()
        q1, q3 = values.quantile([0.25, 0.75]) if len(values) else (np.nan, np.nan)
        rows.append({
            "thuộc_tính": column, "n": len(values), "trung_bình": values.mean(),
            "trung_vị": values.median(), "mode_đầu": modes.iloc[0] if len(modes) else np.nan,
            "số_mode": len(modes), "độ_lệch_chuẩn": values.std(ddof=1),
            "phương_sai": values.var(ddof=1), "min": values.min(), "max": values.max(),
            "Q1": q1, "Q3": q3, "IQR": q3 - q1,
            "skewness": values.skew(), "excess_kurtosis": values.kurt(),
            "tỉ_lệ_bằng_0": values.eq(0).mean(),
        })
    return pd.DataFrame(rows).set_index("thuộc_tính")


def normality_tests(frame: pd.DataFrame, alpha: float = 0.05) -> pd.DataFrame:
    """Đúng quy tắc của đề: n hợp lệ ≤5000 dùng Shapiro, còn lại normaltest.

    D'Agostino dùng chi-square df=2; log10(p) được tính trực tiếp khi p underflow.
    Quyết định chính dùng alpha chưa hiệu chỉnh; Holm là phân tích bổ sung.
    """
    if not 0 < alpha < 1:
        raise ValueError("alpha phải nằm trong (0, 1).")
    rows = []
    for column in frame.select_dtypes(include="number"):
        original = frame[column].to_numpy(dtype=float)
        values = original[np.isfinite(original)]
        n = len(values)
        row = {"thuộc_tính": column, "n_hợp_lệ": n,
               "số_NaN": int(np.isnan(original).sum()),
               "số_vô_cực": int(np.isinf(original).sum()),
               "kiểm_định": "Shapiro–Wilk" if n <= 5000 else "D’Agostino–Pearson",
               "thống_kê": np.nan, "p_value": np.nan, "log10_p": np.nan,
               "quyết_định": "Không kiểm định", "diễn_giải": ""}
        if n < 3:
            row["diễn_giải"] = "Không đủ 3 quan sát hữu hạn."
        elif np.ptp(values) == 0:
            row["diễn_giải"] = "Biến hằng; kiểm định chuẩn không có ý nghĩa."
        else:
            test = stats.shapiro(values) if n <= 5000 else stats.normaltest(values)
            statistic, p_value = float(test.statistic), float(test.pvalue)
            row.update(thống_kê=statistic, p_value=p_value)
            if np.isfinite(p_value):
                # Với df=2, log SF = -K²/2 là biểu thức đúng, kể cả khi p underflow.
                row["log10_p"] = (-statistic / (2 * np.log(10)) if n > 5000
                                    else np.log10(p_value) if p_value > 0 else -np.inf)
                reject = p_value < alpha
                row["quyết_định"] = "Bác bỏ H0" if reject else "Chưa bác bỏ H0"
                row["diễn_giải"] = ("Có bằng chứng lệch phân phối chuẩn."
                                      if reject else "Chưa đủ bằng chứng bác bỏ chuẩn; không chứng minh chuẩn.")
            else:
                row["diễn_giải"] = "Phép kiểm định trả kết quả không hữu hạn."
        rows.append(row)
    if not rows:
        raise ValueError("Không có thuộc tính số để kiểm định.")
    result = pd.DataFrame(rows).set_index("thuộc_tính")
    valid = result["p_value"].notna()
    result["p_Holm"] = np.nan
    if valid.any():
        result.loc[valid, "p_Holm"] = multipletests(result.loc[valid, "p_value"], alpha=alpha, method="holm")[1]
    result["p_hiển_thị"] = result["p_value"].map(format_p_value)
    return result


def correlation_analysis(frame: pd.DataFrame, threshold: float = 0.9) -> tuple:
    """Pairwise deletion cho cả Pearson/Spearman; trả kèm n từng cặp."""
    numeric = frame.select_dtypes(include="number").replace([np.inf, -np.inf], np.nan)
    observed = numeric.notna().astype("int64")
    pair_counts = observed.T @ observed
    matrices = {method: numeric.corr(method=method, min_periods=3)
                for method in ("pearson", "spearman")}
    pairs = []
    for i, first in enumerate(numeric.columns):
        for second in numeric.columns[i + 1:]:
            pearson = matrices["pearson"].loc[first, second]
            spearman = matrices["spearman"].loc[first, second]
            pairs.append({"biến_1": first, "biến_2": second,
                          "n_cặp": int(pair_counts.loc[first, second]),
                          "Pearson": pearson, "Spearman": spearman,
                          "chênh_lệch_tuyệt_đối": abs(pearson - spearman),
                          "Pearson_mạnh": abs(pearson) > threshold,
                          "Spearman_mạnh": abs(spearman) > threshold})
    pairs = pd.DataFrame(pairs)
    return matrices, pair_counts, pairs
