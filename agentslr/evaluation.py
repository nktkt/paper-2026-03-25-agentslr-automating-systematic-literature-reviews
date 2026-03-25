"""Evaluation metrics for AgentSLR pipeline.

Computes precision, recall, F1, sensitivity, specificity, and
Cohen's kappa against human ground truth.
"""

from typing import Dict, List, Set, Tuple


def precision_recall_f1(
    predicted_positives: Set[str],
    true_positives: Set[str],
    all_items: Set[str],
) -> Dict[str, float]:
    """Compute precision, recall, F1 for binary classification.

    Args:
        predicted_positives: Set of IDs predicted as positive (included).
        true_positives: Set of IDs that are truly positive.
        all_items: Set of all item IDs.

    Returns:
        Dict with precision, recall, f1, sensitivity, specificity.
    """
    tp = len(predicted_positives & true_positives)
    fp = len(predicted_positives - true_positives)
    fn = len(true_positives - predicted_positives)
    tn = len(all_items - predicted_positives - true_positives)

    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-8)
    sensitivity = recall  # Same as recall
    specificity = tn / max(tn + fp, 1)

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "sensitivity": sensitivity,
        "specificity": specificity,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    }


def cohens_kappa(
    predictions: List[str],
    ground_truth: List[str],
) -> float:
    """Compute Cohen's kappa for inter-rater agreement.

    Args:
        predictions: List of predicted labels.
        ground_truth: List of true labels.

    Returns:
        Cohen's kappa coefficient (-1 to 1).
    """
    if len(predictions) != len(ground_truth):
        raise ValueError("predictions and ground_truth must have same length")
    if not predictions:
        return 0.0

    n = len(predictions)
    labels = sorted(set(predictions + ground_truth))

    # Build confusion matrix
    matrix: Dict[Tuple[str, str], int] = {}
    for p, g in zip(predictions, ground_truth):
        matrix[(p, g)] = matrix.get((p, g), 0) + 1

    # Observed agreement
    po = sum(matrix.get((l, l), 0) for l in labels) / n

    # Expected agreement
    pe = 0.0
    for l in labels:
        p_pred = sum(matrix.get((l, g), 0) for g in labels) / n
        p_true = sum(matrix.get((p, l), 0) for p in labels) / n
        pe += p_pred * p_true

    if pe >= 1.0:
        return 1.0
    return (po - pe) / (1 - pe)


def extraction_f1(
    predicted_fields: Dict[str, str],
    ground_truth_fields: Dict[str, str],
) -> Dict[str, float]:
    """Compute field-level extraction accuracy.

    Args:
        predicted_fields: Dict of field_name -> predicted value.
        ground_truth_fields: Dict of field_name -> true value.

    Returns:
        Dict with per-field match rate and overall accuracy.
    """
    all_fields = set(predicted_fields.keys()) | set(ground_truth_fields.keys())
    if not all_fields:
        return {"accuracy": 0.0, "matched": 0, "total": 0}

    matched = 0
    details = {}
    for field_name in all_fields:
        pred = str(predicted_fields.get(field_name, "")).strip().lower()
        true = str(ground_truth_fields.get(field_name, "")).strip().lower()
        is_match = pred == true or (pred and true and pred in true)
        details[field_name] = is_match
        if is_match:
            matched += 1

    return {
        "accuracy": matched / len(all_fields),
        "matched": matched,
        "total": len(all_fields),
        "details": details,
    }


def evaluate_screening(
    predictions: List[dict],
    ground_truth: List[dict],
    id_field: str = "article_id",
    decision_field: str = "decision",
) -> dict:
    """Evaluate screening decisions against ground truth.

    Args:
        predictions: List of screening result dicts.
        ground_truth: List of ground truth dicts.
        id_field: Field name for article ID.
        decision_field: Field name for decision.

    Returns:
        Dict with metrics.
    """
    pred_included = {
        p[id_field] for p in predictions if p.get(decision_field) == "include"
    }
    true_included = {
        g[id_field] for g in ground_truth if g.get(decision_field) == "include"
    }
    all_ids = {p[id_field] for p in predictions} | {g[id_field] for g in ground_truth}

    metrics = precision_recall_f1(pred_included, true_included, all_ids)

    # Cohen's kappa
    pred_labels = [p.get(decision_field, "exclude") for p in predictions]
    true_labels = [g.get(decision_field, "exclude") for g in ground_truth]
    if len(pred_labels) == len(true_labels):
        metrics["cohens_kappa"] = cohens_kappa(pred_labels, true_labels)

    return metrics
