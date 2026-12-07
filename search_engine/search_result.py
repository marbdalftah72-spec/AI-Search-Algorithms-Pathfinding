"""Result object shared by every search strategy."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SearchResult:
    algorithm: str
    path: Optional[List[str]]
    cost: float
    expanded: int
    generated: int
    frontier_peak: int
    found: bool = field(default=True)

    def __post_init__(self):
        self.found = self.path is not None

    def __str__(self) -> str:
        if not self.found:
            return f"{self.algorithm:<18} no solution  expanded={self.expanded}"
        route = " -> ".join(str(p) for p in self.path)
        return (
            f"{self.algorithm:<18} cost={self.cost:<7.1f} expanded={self.expanded:<4d} "
            f"generated={self.generated:<4d} frontier_peak={self.frontier_peak:<4d} {route}"
        )
