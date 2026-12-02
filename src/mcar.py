"""Little's MCAR test bằng ML–EM chuẩn đa biến, chỉ dùng NumPy/SciPy.

Tài liệu: Little (1988), DOI 10.1080/01621459.1988.10478722.
Đối chiếu công thức pattern-wise với naniar::mcar_test (R/mcar-test.R).
Đây là hiện thực mới của công thức thống kê, không dùng covariance pairwise
hoặc covariance của complete cases thay cho ML dưới mô hình H0.

EM chỉ ước lượng tham số nuisance cho test. Không trả dataset đã điền khuyết.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import linalg, stats


@dataclass
class LittleMCARResult:
    statistic: float
    df: int
    p_value: float
    n_input: int
    n_used: int
    n_all_missing: int
    n_patterns: int
    iterations: int
    converged: bool
    parameter_change: float
    covariance_condition: float
    mean: pd.Series
    covariance: pd.DataFrame
    patterns: pd.DataFrame
    history: pd.DataFrame


def _observed_loglik(groups, mean, covariance):
    """Log-likelihood của các thành phần thực sự được quan sát, bỏ hằng số Jacobian."""
    total = 0.0
    for observed, values in groups:
        sub_cov = covariance[np.ix_(observed, observed)]
        factor = linalg.cho_factor(sub_cov, lower=True, check_finite=True)
        centered = values - mean[observed]
        quadratic = np.sum(centered * linalg.cho_solve(factor, centered.T).T)
        logdet = 2 * np.log(np.diag(factor[0])).sum()
        total -= 0.5 * (len(values) * (len(observed) * np.log(2 * np.pi) + logdet) + quadratic)
    return float(total)


def little_mcar_test(frame: pd.DataFrame, *, tolerance: float = 1e-8,
                     max_iterations: int = 2000) -> LittleMCARResult:
    """Ước lượng mu/Sigma dưới H0 bằng EM và cộng khoảng cách của các mean theo pattern.

    Nội bộ đổi đơn vị tuyến tính bằng mean/std quan sát để ổn định số học.
    Little statistic bất biến với phép đổi đơn vị khả nghịch này; đây không phải
    fit scaler cho ML. Không ridge/pseudo-inverse: covariance suy biến sẽ báo lỗi.
    Loại rõ các dòng thiếu toàn bộ vì chúng không cung cấp observed likelihood.
    Không hỗ trợ categorical đã mã số, biến hằng hoặc tham số không nhận diện.
    """
    if frame.columns.has_duplicates:
        raise ValueError("Tên cột phải duy nhất.")
    if frame.shape[1] < 2 or len(frame) < 3:
        raise ValueError("Cần ít nhất 2 biến và 3 dòng.")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in frame.dtypes):
        raise ValueError("Little chuẩn đa biến chỉ nhận các cột số, không mã category thành số.")
    if tolerance <= 0 or max_iterations < 1:
        raise ValueError("Tolerance và số vòng lặp phải dương.")
    data = frame.to_numpy(dtype=float, copy=True)
    if np.isinf(data).any():
        raise ValueError("Có giá trị vô cực; kiểm tra dữ liệu trước khi kiểm định.")
    n_input, p = data.shape
    all_missing = np.isnan(data).all(axis=1)
    data = data[~all_missing]
    if not np.isnan(data).any():
        raise ValueError("Không có pattern thiếu để kiểm định (df=0).")
    if len(data) < 3 or np.any(np.isfinite(data).sum(axis=0) < 2):
        raise ValueError("Mỗi cột cần ít nhất 2 giá trị quan sát.")
    offset = np.nanmean(data, axis=0)
    scale = np.nanstd(data, axis=0, ddof=0)
    if np.any(scale <= 0):
        raise ValueError("Có biến hằng; covariance suy biến.")
    data = (data - offset) / scale
    available = np.isfinite(data)
    if np.any(available.astype(int).T @ available.astype(int) < 2):
        raise ValueError("Có cặp biến không đủ quan sát chung để nhận diện covariance.")
    masks, pattern_id = np.unique(available, axis=0, return_inverse=True)
    groups = [(np.flatnonzero(mask), data[pattern_id == i][:, mask])
              for i, mask in enumerate(masks)]
    degrees = sum(len(observed) for observed, _ in groups) - p
    if degrees <= 0:
        raise ValueError("Bậc tự do không dương; không thể thực hiện Little's test.")

    mean = np.nanmean(data, axis=0)
    covariance = np.diag(np.nanvar(data, axis=0, ddof=0))
    n = len(data)
    old_loglik = _observed_loglik(groups, mean, covariance)
    history = []
    converged = False
    for iteration in range(1, max_iterations + 1):
        first_moment = np.zeros(p)
        second_moment = np.zeros((p, p))
        for observed, values in groups:
            missing = np.setdiff1d(np.arange(p), observed)
            expected = np.empty((len(values), p))
            expected[:, observed] = values
            conditional_cov = None
            if len(missing):
                sigma_oo = covariance[np.ix_(observed, observed)]
                sigma_om = covariance[np.ix_(observed, missing)]
                beta = linalg.solve(sigma_oo, sigma_om, assume_a="pos").T
                expected[:, missing] = mean[missing] + (values - mean[observed]) @ beta.T
                conditional_cov = covariance[np.ix_(missing, missing)] - beta @ sigma_om
            first_moment += expected.sum(axis=0)
            second_moment += expected.T @ expected
            if conditional_cov is not None:
                # E[XX'] = E[X]E[X]' + Var(X|observed), không chỉ mean filling.
                second_moment[np.ix_(missing, missing)] += len(values) * conditional_cov
        new_mean = first_moment / n
        new_covariance = second_moment / n - np.outer(new_mean, new_mean)
        new_covariance = (new_covariance + new_covariance.T) / 2
        try:
            linalg.cholesky(new_covariance, lower=True)
        except linalg.LinAlgError as exc:
            raise ValueError("EM cho covariance không xác định dương; kiểm tra phụ thuộc tuyến tính.") from exc
        new_loglik = _observed_loglik(groups, new_mean, new_covariance)
        change = max(np.max(np.abs(new_mean - mean)), np.max(np.abs(new_covariance - covariance)))
        if new_loglik < old_loglik - 1e-8 * max(1.0, abs(old_loglik)):
            raise RuntimeError("Observed likelihood giảm vượt sai số số học; không dùng p-value.")
        history.append({"iteration": iteration, "observed_loglik": new_loglik,
                        "parameter_change": float(change)})
        mean, covariance = new_mean, new_covariance
        old_loglik = new_loglik
        if change < tolerance:
            converged = True
            break
    if not converged:
        raise RuntimeError(f"EM chưa hội tụ sau {max_iterations} vòng; không báo p-value giả.")
    condition = float(np.linalg.cond(covariance))
    if not np.isfinite(condition) or condition > 1e12:
        raise ValueError(f"Covariance quá kém điều kiện (condition={condition:.3g}).")

    contributions = []
    for i, (observed, values) in enumerate(groups):
        difference = values.mean(axis=0) - mean[observed]
        sub_cov = covariance[np.ix_(observed, observed)]
        contribution = float(len(values) * difference @ linalg.solve(sub_cov, difference, assume_a="pos"))
        contributions.append({
            "pattern": i + 1, "n": len(values), "n_observed_variables": len(observed),
            "observed_variables": ", ".join(frame.columns[observed]),
            "missing_variables": ", ".join(frame.columns[np.flatnonzero(~masks[i])]),
            "chi2_contribution": contribution,
        })
    pattern_table = pd.DataFrame(contributions)
    statistic = float(pattern_table["chi2_contribution"].sum())
    return LittleMCARResult(
        statistic=statistic, df=int(degrees), p_value=float(stats.chi2.sf(statistic, degrees)),
        n_input=n_input, n_used=n, n_all_missing=int(all_missing.sum()),
        n_patterns=len(groups), iterations=iteration, converged=converged,
        parameter_change=float(change), covariance_condition=condition,
        mean=pd.Series(mean * scale + offset, index=frame.columns, name="ML_mean"),
        covariance=pd.DataFrame(covariance * np.outer(scale, scale), index=frame.columns, columns=frame.columns),
        patterns=pattern_table, history=pd.DataFrame(history),
    )
