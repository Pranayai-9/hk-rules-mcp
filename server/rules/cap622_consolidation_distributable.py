from typing import Any, Dict

PACK = "accounting"

def handle_cap622_accounting_gates(data: Dict[str, Any]) -> Dict[str, Any]:
    fy_end = data["financial_year_end_date"]
    is_listed = data["is_listed_company"]
    
    realized_pool = max(0, data["accumulated_realized_profits_cents"] - data["accumulated_realized_losses_cents"])
    undistributable = max(0, data.get("accumulated_unrealized_profits_cents", 0) - data.get("accumulated_unrealized_losses_cents", 0)) + data.get("other_statutory_undistributable_reserves_cents", 0)
    
    s298_headroom = None
    if is_listed:
        s298_headroom = max(0, data["net_assets_cents"] - data["called_up_share_capital_cents"] - undistributable)
        max_div = min(realized_pool, s298_headroom)
        constraint = "s298_listed_net_assets" if s298_headroom < realized_pool else "s297_realized_profits"
    else:
        max_div = realized_pool
        constraint = "s297_realized_profits"
        
    if not data.get("post_distribution_solvency_confirmed", True):
        constraint = "solvency_block"
        max_div = 0
        
    # Consolidation
    s379_exemption = "none"
    if data.get("has_subsidiaries") and data.get("parent_is_body_corporate"):
        if data.get("is_wholly_owned_subsidiary"): s379_exemption = "s379_3_a_wholly_owned"
        elif data.get("written_notice_at_least_6m_before_fye") and data.get("member_consolidation_requests_at_3m_before_fye", 0) == 0: s379_exemption = "s379_3_b_6m_notice_zero_objection"
        elif fy_end >= "2019-02-01" and data.get("all_members_agreed_in_writing_on_or_before_fye"): s379_exemption = "s379_3_c_unanimous_written_agreement"

    # Dormancy
    s447_exempt = (not is_listed and data.get("dormant_special_resolution_delivered_to_cr") and data.get("non_exempt_accounting_transactions_count") == 0 and not data.get("is_s5_7_excluded_institution"))

    return {
        "ok": True,
        "s297_realized_pool_cents": realized_pool,
        "s298_applies": is_listed,
        "undistributable_reserves_cents": undistributable,
        "s298_net_asset_headroom_cents": s298_headroom,
        "max_distributable_dividend_cents": max_div,
        "governing_distribution_constraint": constraint,
        "proposed_dividend_lawful": data.get("proposed_dividend_cents", 0) <= max_div,
        "dividend_excess_over_cap_cents": max(0, data.get("proposed_dividend_cents", 0) - max_div),
        "consolidation_required": s379_exemption == "none",
        "s379_3_consolidation_exempt": s379_exemption != "none",
        "s379_3_exemption_basis": s379_exemption,
        "s447_dormant_audit_exempt": s447_exempt
    }