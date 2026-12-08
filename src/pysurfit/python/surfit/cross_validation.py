"""Spatial cross-validation for a gridding workflow.

Random k-fold is optimistic when samples are clustered: neighbouring points
leak information between the training and validation sets.  This module makes
the fold geometry explicit and reports held-out error, not an uncertainty
model.  It does not solve anything itself; the caller supplies a ``build``
callback that returns a solved task or ``(values, extent)`` for one fold.

The default ``mode="random"`` is the cheap check.  Use ``mode="block"`` when
the samples have spatial structure: points are grouped into rectangular blocks,
and whole blocks are assigned to folds.  Choose the block size from the
variogram range when one is available; a block smaller than the range leaks.
"""

from typing import Any

import numpy as np

from surfit import _surfit as _core  # type: ignore[attr-defined]
from surfit.diagnostics import point_residuals


def _points(x: Any, y: Any) -> tuple[Any, Any]:
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    if x.size != y.size:
        raise ValueError("x and y must have the same length")
    if x.size < 2:
        raise ValueError("cross-validation needs at least two points")
    return x, y


def _block_size(x: Any, y: Any, folds: Any, block: Any) -> Any:
    if block is None:
        span = max(float(np.ptp(x)), float(np.ptp(y)))
        if span <= 0:
            raise ValueError("cannot infer a block size from zero extent")
        return span / np.sqrt(folds)
    if np.isscalar(block):
        size = float(np.asarray(block, dtype=float).item())
        return size, size
    block = tuple(float(value) for value in block)
    if len(block) != 2 or min(block) <= 0:
        raise ValueError("block must be a positive number or a (x, y) pair")
    return block


def block_labels(x: Any, y: Any, block: Any) -> Any:
    """Return one integer block id per point, numbered from zero."""
    x, y = _points(x, y)
    block_x, block_y = _block_size(x, y, 1, block)
    ix = np.floor((x - float(np.min(x))) / block_x).astype(int)
    iy = np.floor((y - float(np.min(y))) / block_y).astype(int)
    raw = ix + iy * (int(ix.max()) + 1)
    _, labels = np.unique(raw, return_inverse=True)
    return labels


def fold_assignment(x: Any, y: Any, folds: Any = 4, mode: str = "random",
                    block: Any = None, seed: Any = 0,
                    groups: Any = None) -> Any:
    """Return one fold label per point.

    ``mode="random"`` shuffles the point indices; ``mode="kfold"`` keeps the
    input order (useful when the caller already stratified the file);
    ``mode="block"`` groups points into rectangular blocks and assigns whole
    blocks to folds.  The returned labels are integers ``0 .. folds - 1``.
    """
    x, y = _points(x, y)
    if mode == "group":
        if groups is None:
            raise ValueError("mode='group' needs groups")
        groups = np.asarray(groups).ravel()
        if groups.size != x.size:
            raise ValueError("groups must have one value per point")
        unique, inverse = np.unique(groups, return_inverse=True)
        if folds is None:
            folds = unique.size
        if folds < 2 or folds > unique.size:
            raise ValueError(
                "group folds must be between 2 and %d" % unique.size)
        rng = np.random.default_rng(seed)
        order = rng.permutation(unique.size)
        group_fold = {int(value): int(order[pos] % folds)
                      for pos, value in enumerate(np.arange(unique.size))}
        return np.array([group_fold[int(value)] for value in inverse],
                        dtype=int)

    if folds is None:
        raise ValueError("folds is required for random/kfold/block")
    if folds < 2:
        raise ValueError("folds must be at least 2")
    if folds > x.size:
        raise ValueError("folds cannot exceed the number of points")
    rng = np.random.default_rng(seed)

    if mode in ("random", "kfold"):
        order = rng.permutation(x.size) if mode == "random" else np.arange(x.size)
        labels = np.empty(x.size, dtype=int)
        labels[order] = np.arange(x.size) % folds
        return labels

    if mode != "block":
        raise ValueError("mode must be 'random', 'kfold' or 'block', not %r"
                         % (mode,))
    labels = block_labels(x, y, block)
    ids = np.unique(labels)
    if ids.size < folds:
        raise ValueError(
            "block size gives %d blocks for %d folds; use a smaller block"
            % (ids.size, folds))
    order = rng.permutation(ids.size)
    block_fold = {int(value): int(order[pos] % folds)
                  for pos, value in enumerate(ids)}
    return np.array([block_fold[int(value)] for value in labels], dtype=int)


def _values_and_extent(result: Any, extent: Any) -> tuple[Any, Any]:
    if isinstance(result, tuple):
        if len(result) != 2:
            raise TypeError("build() tuple must be (values, extent)")
        return np.asarray(result[0], dtype=float), result[1]
    if hasattr(result, "values") and callable(result.values):
        values = np.asarray(result.values(), dtype=float)
        position = int(result.surf_count()) - 1
        if position < 0:
            raise ValueError("build() returned a task without a surface")
        return values, _core.surf_extent(position)
    if extent is None:
        raise TypeError(
            "build() must return a task, (values, extent), or an array with "
            "the extent= argument set")
    return np.asarray(result, dtype=float), extent


def _metrics(residuals: Any, weights: Any) -> dict[str, Any]:
    residuals = np.asarray(residuals, dtype=float)
    weights = np.asarray(weights, dtype=float)
    if residuals.size == 0:
        return {"n": 0, "rmse": float("nan"), "bias": float("nan"),
                "mae": float("nan"), "weighted_mse": float("nan")}
    weight_sum = float(weights.sum())
    return {
        "n": int(residuals.size),
        "rmse": float(np.sqrt(np.mean(residuals * residuals))),
        "bias": float(np.mean(residuals)),
        "mae": float(np.mean(np.abs(residuals))),
        "weighted_mse": float(np.sum(weights * residuals * residuals)
                              / weight_sum),
    }


def cross_validate(build: Any, x: Any, y: Any, z: Any, weights: Any = None,
                   folds: Any = 4, mode: str = "random", block: Any = None,
                   seed: Any = 0, extent: Any = None, groups: Any = None,
                   n_jobs: int = 1) -> dict[str, Any]:
    """Run spatial cross-validation and return held-out summary metrics.

    ``build(train_indices, train_weights)`` must return a solved task,
    ``(values, extent)``, or an array when ``extent`` is given.  ``train_weights``
    is ``None`` when no weights were supplied.  The callback must build a model
    from that fold's training points only; the validation points are never
    passed to it.

    The result is JSON-ready: per-fold RMSE, bias, MAE and weighted MSE, plus
    the same metrics over all held-out points.  These are point errors under
    the fold design, not a posterior or a map of uncertainty.  ``n_jobs`` fans
    independent folds out to a thread pool; ``build`` must create a separate
    Session per call and must not share mutable state.
    """
    x, y = _points(x, y)
    z = np.asarray(z, dtype=float).ravel()
    if z.size != x.size:
        raise ValueError("z must have one value per point")
    has_weights = weights is not None
    if not has_weights:
        weights = np.ones(x.size, dtype=float)
    else:
        weights = np.asarray(weights, dtype=float).ravel()
        if weights.size != x.size:
            raise ValueError("weights must have one value per point")

    labels = fold_assignment(x, y, folds=folds, mode=mode, block=block,
                             seed=seed, groups=groups)
    if folds is None:
        folds = int(labels.max()) + 1
    if n_jobs < 1:
        raise ValueError("n_jobs must be positive")
    if groups is not None:
        groups = np.asarray(groups).ravel()

    def run_fold(number: int) -> Any:
        train = np.flatnonzero(labels != number)
        test = np.flatnonzero(labels == number)
        if train.size == 0 or test.size == 0:
            raise ValueError(
                "fold %d is empty; use a smaller block or more blocks"
                % number)
        train_weights = weights[train] if has_weights else None
        result = build(train, train_weights)
        values, result_extent = _values_and_extent(result, extent)
        stats = point_residuals(values, result_extent, x[test], y[test],
                                z[test], weights[test])
        used_weights = weights[test][stats["used"]]
        details = _metrics(stats["residuals"], used_weights)
        details.update({"fold": number, "n_train": int(train.size),
                        "n_test": int(test.size)})
        group_values = None
        if groups is not None:
            group_values = groups[test][stats["used"]]
        return stats["residuals"], used_weights, group_values, details

    if n_jobs == 1:
        results = [run_fold(number) for number in range(folds)]
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=n_jobs) as pool:
            results = list(pool.map(run_fold, range(folds)))
    fold_details = [item[3] for item in results]
    all_residuals = [item[0] for item in results]
    all_weights = [item[1] for item in results]
    all_groups = [item[2] for item in results if item[2] is not None]

    residuals = np.concatenate(all_residuals) if all_residuals else np.array([])
    used_weights = np.concatenate(all_weights) if all_weights else np.array([])
    overall = _metrics(residuals, used_weights)
    overall.update({"folds": folds, "mode": mode,
                    "block": list(block) if isinstance(block, tuple) else block,
                    "fold_details": fold_details})
    if groups is not None:
        group_values = np.concatenate(all_groups) if all_groups else np.array([])
        group_details = []
        for value in np.unique(group_values):
            selected = group_values == value
            metrics = _metrics(residuals[selected], used_weights[selected])
            metrics["group"] = value.item() if hasattr(value, "item") else value
            group_details.append(metrics)
        overall["group_details"] = group_details
    return overall
