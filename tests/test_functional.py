import pytest 
from src.manager import Manager
from src.models import Bill, Parameters, Transfer

def test_tenants_total_due():
    parameters = Parameters()
    manager = Manager(parameters)

    apartment_costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)

    tenants_total_due = sum(ts.total_due_pln for ts in tenants_settlements)
    assert settlement.total_due_pln == apartment_costs
    assert tenants_total_due == pytest.approx(apartment_costs)


def test_tenants_total_due_equals_1000():
    parameters = Parameters()
    manager = Manager(parameters)

    manager.bills.clear()
    manager.bills.append(Bill(
        amount_pln=1000.0,
        date_due='2025-02-15',
        apartment='apart-polanka',
        settlement_year=2025,
        settlement_month=1,
        type='rent'
    ))

    apartment_costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)

    tenants_total_due = sum(ts.total_due_pln for ts in tenants_settlements)
    assert apartment_costs == 1000.0
    assert tenants_total_due == pytest.approx(1000.0)

def test_get_debtors():
    manager = Manager(Parameters())

    assert manager.get_debtors("apart-polanka", month=1, year=2025) == []

    manager.transfers = [
        Transfer(
            amount_pln=1500.0,
            date="2025-01-04",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-1",
        ),
        Transfer(
            amount_pln=1000.0,
            date="2025-01-05",
            settlement_year=2025,
            settlement_month=1,
            tenant="tenant-2",
        ),
    ]
    debtors = manager.get_debtors("apart-polanka", month=1, year=2025)
    assert [tenant.name for tenant in debtors] == ["Adam Kowalski", "Ewa Adamska"]

    assert manager.get_debtors("nieistniejace-mieszkanie", month=1, year=2025) is None
    with pytest.raises(ValueError):
        manager.get_debtors("apart-polanka", month=0, year=2025)
    with pytest.raises(ValueError):
        manager.get_debtors("apart-polanka", month=13, year=2025)
