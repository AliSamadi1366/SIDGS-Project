"""QualityReport of Dataset Management. See SDS 5.3.2.

OWNER: Ripudaman Singh
"""
from dataclasses import dataclass, field


@dataclass
class QualityReport:
    """Result of one quality check."""

    checked_count: int = 0
    passed_count: int = 0
    problems: list[str] = field(default_factory=list)

    def add_problem(self, problem: str) -> None:
        """Add one problem (with its reason) to the list."""
        self.problems.append(problem)

    def set_counts(self, checked: int, passed: int) -> None:
        """Set the number of records checked and passed."""
        self.checked_count = checked
        self.passed_count = passed
