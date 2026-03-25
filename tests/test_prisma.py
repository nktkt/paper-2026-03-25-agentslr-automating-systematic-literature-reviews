"""Tests for PRISMA flow tracking."""
import pytest
from agentslr.prisma import PRISMAFlow


class TestPRISMAFlow:
    def test_identification(self):
        p = PRISMAFlow()
        p.update_identification(100, 5)
        assert p.records_screened == 95

    def test_abstract_screening(self):
        p = PRISMAFlow()
        p.update_identification(100)
        p.update_abstract_screening(60)
        assert p.fulltext_assessed == 40

    def test_fulltext_screening(self):
        p = PRISMAFlow()
        p.update_identification(100)
        p.update_abstract_screening(60)
        p.update_fulltext_screening(15)
        assert p.studies_included == 25

    def test_to_text(self):
        p = PRISMAFlow()
        p.update_identification(200, 10)
        p.update_abstract_screening(120)
        p.update_fulltext_screening(30)
        text = p.to_text()
        assert "200" in text
        assert "PRISMA" in text

    def test_to_dict(self):
        p = PRISMAFlow()
        p.update_identification(50)
        d = p.to_dict()
        assert d["identification"]["records_identified"] == 50
