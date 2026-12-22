from decimal import Decimal
import pytest
from travel.route_optimizer import best_route, NoRouteError

def test_asymmetric_directed_costs():
    costs = {(1,2): Decimal('1'), (2,3): Decimal('1'), (3,1): Decimal('1'),
             (1,3): Decimal('2'), (3,2): Decimal('2'), (2,1): Decimal('2')}
    route, cost = best_route(1, [2,3], costs, True)
    assert route == [1,2,3,1] and cost == Decimal('3')

def test_lexicographic_tie_break():
    costs = {(i,j): Decimal('1') for i in (1,2,3) for j in (1,2,3) if i != j}
    route, cost = best_route(1, [3,2], costs, True)
    assert route == [1,2,3,1] and cost == Decimal('3')

def test_unreachable_route():
    with pytest.raises(NoRouteError):
        best_route(1, [2,3], {(1,2): Decimal('1')}, True)
