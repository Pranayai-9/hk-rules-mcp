import pytest
from server.rules.cap622_consolidation_distributable import handle_cap622_accounting_gates

def test_cap622_logic():
    data = {"financial_year_end_date": "2026-12-31", "is_listed_company": True, "accumulated_realized_profits_cents": 800000000, "accumulated_realized_losses_cents": 0, "accumulated_unrealized_losses_cents": 300000000, "called_up_share_capital_cents": 1000000000, "net_assets_cents": 1500000000, "proposed_dividend_cents": 600000000}
    res = handle_cap622_accounting_gates(data)
    assert res["proposed_dividend_lawful"] is False
    assert res["s379_3_consolidation_exempt"] is False