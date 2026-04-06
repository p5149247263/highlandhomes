from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from scripts.config import SEED


@dataclass
class ClassificationResult:
    best_name: str
    best_model: Pipeline
    metrics: dict[str, float]
    test_frame: pd.DataFrame
    feature_importance: pd.DataFrame


@dataclass
class RegressionResult:
    best_name: str
    best_model: Pipeline
    metrics: dict[str, float]
    test_frame: pd.DataFrame
    feature_importance: pd.DataFrame


def _safe_prob(model: Pipeline, x: pd.DataFrame) -> np.ndarray:
    if hasattr(model.named_steps["model"], "predict_proba"):
        return model.predict_proba(x)[:, 1]
    preds = model.predict(x)
    return np.clip(preds, 0.0, 1.0)


def _classification_metrics(y_true: np.ndarray, y_prob: np.ndarray) -> dict[str, float]:
    y_pred = (y_prob >= 0.5).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
    }


def _regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    return {
        "rmse": rmse,
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "r2": float(r2_score(y_true, y_pred)),
    }


def _try_xgboost_classifier() -> BaseEstimator | None:
    try:
        from xgboost import XGBClassifier

        return XGBClassifier(
            n_estimators=250,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            eval_metric="logloss",
            random_state=SEED,
        )
    except Exception:
        return None


def _try_xgboost_regressor() -> BaseEstimator | None:
    try:
        from xgboost import XGBRegressor

        return XGBRegressor(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            random_state=SEED,
        )
    except Exception:
        return None


def _extract_feature_importance(model: Pipeline, preprocessor: ColumnTransformer) -> pd.DataFrame:
    feature_names = preprocessor.get_feature_names_out()
    learner = model.named_steps["model"]

    importance: np.ndarray
    if hasattr(learner, "feature_importances_"):
        importance = np.asarray(learner.feature_importances_)
    elif hasattr(learner, "coef_"):
        coef = np.asarray(learner.coef_)
        if coef.ndim > 1:
            coef = coef[0]
        importance = np.abs(coef)
    else:
        importance = np.zeros(len(feature_names), dtype=float)

    frame = pd.DataFrame({"feature": feature_names, "importance": importance})
    return frame.sort_values("importance", ascending=False).reset_index(drop=True)


def train_binary_classifier(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_col: str,
    preprocessor: ColumnTransformer,
) -> ClassificationResult:
    x = df[feature_cols]
    y = df[target_col].astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=SEED,
        stratify=y,
    )

    candidates: list[tuple[str, BaseEstimator]] = [
        ("logistic_regression", LogisticRegression(max_iter=1200, random_state=SEED)),
        ("gradient_boosting", GradientBoostingClassifier(random_state=SEED)),
    ]

    xgb = _try_xgboost_classifier()
    if xgb is not None:
        candidates.append(("xgboost", xgb))

    best_name = ""
    best_model: Pipeline | None = None
    best_metrics: dict[str, float] = {}
    best_prob: np.ndarray | None = None

    for name, estimator in candidates:
        model = Pipeline(steps=[("preprocessor", preprocessor), ("model", estimator)])
        model.fit(x_train, y_train)
        probs = _safe_prob(model, x_test)
        metrics = _classification_metrics(y_test.to_numpy(), probs)
        if not best_metrics or metrics["roc_auc"] > best_metrics["roc_auc"]:
            best_name = name
            best_model = model
            best_metrics = metrics
            best_prob = probs

    assert best_model is not None and best_prob is not None

    test_frame = x_test.copy()
    test_frame[target_col] = y_test.values
    test_frame["pred_score"] = best_prob
    test_frame["pred_label"] = (best_prob >= 0.5).astype(int)

    fitted_pre = best_model.named_steps["preprocessor"]
    importance = _extract_feature_importance(best_model, fitted_pre)

    return ClassificationResult(
        best_name=best_name,
        best_model=best_model,
        metrics=best_metrics,
        test_frame=test_frame,
        feature_importance=importance,
    )


def train_regressor(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_col: str,
    preprocessor: ColumnTransformer,
) -> RegressionResult:
    x = df[feature_cols]
    y = df[target_col].astype(float)

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=SEED,
    )

    candidates: list[tuple[str, BaseEstimator]] = [
        ("gradient_boosting_regressor", GradientBoostingRegressor(random_state=SEED)),
    ]

    xgb = _try_xgboost_regressor()
    if xgb is not None:
        candidates.append(("xgboost_regressor", xgb))

    best_name = ""
    best_model: Pipeline | None = None
    best_metrics: dict[str, float] = {}
    best_preds: np.ndarray | None = None

    for name, estimator in candidates:
        model = Pipeline(steps=[("preprocessor", preprocessor), ("model", estimator)])
        model.fit(x_train, y_train)
        preds = model.predict(x_test)
        metrics = _regression_metrics(y_test.to_numpy(), preds)
        if not best_metrics or metrics["rmse"] < best_metrics["rmse"]:
            best_name = name
            best_model = model
            best_metrics = metrics
            best_preds = preds

    assert best_model is not None and best_preds is not None

    test_frame = x_test.copy()
    test_frame[target_col] = y_test.values
    test_frame["pred_value"] = best_preds

    fitted_pre = best_model.named_steps["preprocessor"]
    importance = _extract_feature_importance(best_model, fitted_pre)

    return RegressionResult(
        best_name=best_name,
        best_model=best_model,
        metrics=best_metrics,
        test_frame=test_frame,
        feature_importance=importance,
    )


def score_probabilities(model: Pipeline, features: pd.DataFrame) -> np.ndarray:
    return _safe_prob(model, features)
