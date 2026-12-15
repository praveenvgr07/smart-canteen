import hashlib
import json
import logging
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline

from app.config import PROJECT_ROOT, get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LoadedDemandModel:
    pipeline: Pipeline
    feature_names: tuple[str, ...]
    numeric_features: tuple[str, ...]
    categorical_features: tuple[str, ...]
    estimator_name: str
    model_label: str
    model_version: str
    sha256: str


def _compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_model_info() -> dict:
    info_path = PROJECT_ROOT / "ml" / "model_info.json"
    if info_path.is_file():
        try:
            return json.loads(info_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            logger.warning("Could not parse model_info.json; using defaults.")
    return {}


@lru_cache(maxsize=1)
def get_demand_model() -> LoadedDemandModel:
    settings = get_settings()
    model_path = settings.MODEL_PATH.resolve()

    if not model_path.exists() or not model_path.is_file():
        raise FileNotFoundError(f"ML model artifact not found at: {model_path}")

    if model_path.suffix.lower() not in {".pkl", ".joblib"}:
        raise ValueError(f"Unsupported model artifact extension: {model_path.suffix}")

    sha256 = _compute_sha256(model_path)
    loaded = joblib.load(model_path)

    if not isinstance(loaded, Pipeline) or not hasattr(loaded, "predict"):
        raise TypeError("Loaded ML artifact is not a valid scikit-learn Pipeline.")

    if not hasattr(loaded, "feature_names_in_"):
        raise ValueError("Loaded ML pipeline does not expose feature_names_in_.")

    feature_names = tuple(str(col) for col in loaded.feature_names_in_)

    preprocessor = loaded.named_steps.get("preprocessor")
    numeric_features: tuple[str, ...] = ()
    categorical_features: tuple[str, ...] = ()
    if preprocessor is not None and hasattr(preprocessor, "transformers_"):
        for tname, _, cols in preprocessor.transformers_:
            if tname == "num":
                numeric_features = tuple(str(c) for c in cols)
            elif tname == "cat":
                categorical_features = tuple(str(c) for c in cols)

    if not numeric_features or not categorical_features:
        raise ValueError("Could not extract numeric/categorical schema from pipeline.")

    estimator = loaded.named_steps.get("model")
    estimator_name = type(estimator).__name__ if estimator is not None else "Unknown"

    info = _load_model_info()
    model_label = str(info.get("algorithm", estimator_name))
    model_version = str(info.get("model_version", "1.0"))

    logger.info(
        "Loaded ML model artifact (%s, version=%s, features=%d, sha256=%s...)",
        estimator_name,
        model_version,
        len(feature_names),
        sha256[:12],
    )

    return LoadedDemandModel(
        pipeline=loaded,
        feature_names=feature_names,
        numeric_features=numeric_features,
        categorical_features=categorical_features,
        estimator_name=estimator_name,
        model_label=model_label,
        model_version=model_version,
        sha256=sha256,
    )
