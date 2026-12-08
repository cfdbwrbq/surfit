"""Select a smoothing/regularisation parameter with spatial CV.

The engine's point weight, completer weights and tolerance are usually chosen
by hand.  This helper runs the same spatial CV for each candidate and returns
the best score; it does not change the solver or claim an optimal model.
"""

from typing import Any
from surfit.cross_validation import cross_validate


def select_parameter(build: Any, x: Any, y: Any, z: Any, parameters: Any, weights: Any=None, folds: Any=4,
                     mode: Any="block", block: Any=None, seed: Any=0, metric: Any="rmse",
                     groups: Any=None, n_jobs: Any=1) -> Any:
    """Run spatial CV for each candidate and return the best parameter.

    ``build(parameter, train_indices, train_weights)`` must return a solved
    task, ``(values, extent)`` or an array with ``extent=``.  The returned
    ``scores`` table is JSON-ready; the selection metric is ``rmse``.
    """
    parameters = list(parameters)
    if not parameters:
        raise ValueError("parameters must not be empty")
    if metric != "rmse":
        raise ValueError("only metric='rmse' is supported")
    scores = []
    for parameter in parameters:
        def builder(train: Any, train_weights: Any, parameter: Any=parameter) -> Any:
            return build(parameter, train, train_weights)

        result = cross_validate(
            builder, x, y, z, weights=weights, folds=folds, mode=mode,
            block=block, seed=seed, groups=groups, n_jobs=n_jobs)
        scores.append({
            "parameter": parameter,
            "rmse": result["rmse"],
            "bias": result["bias"],
            "mae": result["mae"],
            "n": result["n"],
        })
    best = min(scores, key=lambda item: item[metric])
    return {
        "parameter": best["parameter"],
        "metric": metric,
        "score": best[metric],
        "scores": scores,
    }
