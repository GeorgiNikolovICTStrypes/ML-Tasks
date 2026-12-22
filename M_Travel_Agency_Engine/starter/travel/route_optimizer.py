from decimal import Decimal
from typing import Mapping

class NoRouteError(ValueError):
    """Raised when the directed graph has no complete route."""


def best_route(start_id: int, visit_ids: list[int],
               costs: Mapping[tuple[int, int], Decimal],
               return_to_start: bool) -> tuple[list[int], Decimal]:
    """Return the exact minimum-cost path and its Decimal cost.

    Use a deterministic lexicographic tie-break on the sequence of visit_ids.
    Missing directed edges are not traversable. Implement this function.
    """
    raise NotImplementedError('Implement the exact route optimizer')
