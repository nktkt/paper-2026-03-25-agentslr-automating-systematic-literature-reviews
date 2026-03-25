"""Tests for evaluation metrics."""
import pytest
from agentslr.evaluation import precision_recall_f1, cohens_kappa, extraction_f1


class TestPrecisionRecallF1:
    def test_perfect(self):
        m = precision_recall_f1({"a", "b"}, {"a", "b"}, {"a", "b", "c"})
        assert m["precision"] == 1.0
        assert m["recall"] == 1.0
        assert m["f1"] == 1.0

    def test_no_overlap(self):
        m = precision_recall_f1({"a"}, {"b"}, {"a", "b"})
        assert m["precision"] == 0.0
        assert m["recall"] == 0.0

    def test_partial(self):
        m = precision_recall_f1({"a", "b"}, {"a", "c"}, {"a", "b", "c", "d"})
        assert m["tp"] == 1
        assert m["fp"] == 1
        assert m["fn"] == 1


class TestCohensKappa:
    def test_perfect_agreement(self):
        k = cohens_kappa(["a", "b", "a"], ["a", "b", "a"])
        assert k == 1.0

    def test_empty(self):
        assert cohens_kappa([], []) == 0.0

    def test_mismatch_length(self):
        with pytest.raises(ValueError):
            cohens_kappa(["a"], ["a", "b"])


class TestExtractionF1:
    def test_perfect(self):
        m = extraction_f1({"cfr": "0.4"}, {"cfr": "0.4"})
        assert m["accuracy"] == 1.0

    def test_partial(self):
        m = extraction_f1({"cfr": "0.4", "r0": "1.5"}, {"cfr": "0.4", "r0": "2.0"})
        assert 0 < m["accuracy"] < 1

    def test_empty(self):
        m = extraction_f1({}, {})
        assert m["accuracy"] == 0.0
