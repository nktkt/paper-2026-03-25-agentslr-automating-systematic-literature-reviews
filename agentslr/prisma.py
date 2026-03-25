"""PRISMA flow diagram tracking.

Tracks article counts through each stage of the systematic review
pipeline per PRISMA 2020 guidelines.
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class PRISMAFlow:
    """PRISMA flow diagram data."""

    # Identification
    records_identified: int = 0
    duplicates_removed: int = 0

    # Screening
    records_screened: int = 0
    records_excluded_abstract: int = 0

    # Eligibility
    fulltext_assessed: int = 0
    fulltext_excluded: int = 0
    fulltext_exclusion_reasons: Dict[str, int] = field(default_factory=dict)

    # Included
    studies_included: int = 0

    def update_identification(self, identified: int, duplicates: int = 0):
        self.records_identified = identified
        self.duplicates_removed = duplicates
        self.records_screened = identified - duplicates

    def update_abstract_screening(self, excluded: int):
        self.records_excluded_abstract = excluded
        self.fulltext_assessed = self.records_screened - excluded

    def update_fulltext_screening(self, excluded: int, reasons: Dict[str, int] = None):
        self.fulltext_excluded = excluded
        self.fulltext_exclusion_reasons = reasons or {}
        self.studies_included = self.fulltext_assessed - excluded

    def to_text(self) -> str:
        """Generate text representation of PRISMA flow."""
        lines = [
            "PRISMA 2020 Flow Diagram",
            "=" * 40,
            "",
            "IDENTIFICATION",
            f"  Records identified: {self.records_identified}",
            f"  Duplicates removed: {self.duplicates_removed}",
            "",
            "SCREENING",
            f"  Records screened: {self.records_screened}",
            f"  Excluded (abstract): {self.records_excluded_abstract}",
            "",
            "ELIGIBILITY",
            f"  Full-text assessed: {self.fulltext_assessed}",
            f"  Excluded (full-text): {self.fulltext_excluded}",
        ]
        if self.fulltext_exclusion_reasons:
            for reason, count in self.fulltext_exclusion_reasons.items():
                lines.append(f"    - {reason}: {count}")
        lines += [
            "",
            "INCLUDED",
            f"  Studies included: {self.studies_included}",
        ]
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "identification": {
                "records_identified": self.records_identified,
                "duplicates_removed": self.duplicates_removed,
            },
            "screening": {
                "records_screened": self.records_screened,
                "excluded_abstract": self.records_excluded_abstract,
            },
            "eligibility": {
                "fulltext_assessed": self.fulltext_assessed,
                "fulltext_excluded": self.fulltext_excluded,
                "exclusion_reasons": self.fulltext_exclusion_reasons,
            },
            "included": {
                "studies_included": self.studies_included,
            },
        }
