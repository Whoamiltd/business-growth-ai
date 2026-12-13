"""Deterministic business calculations and goal comparisons."""

def money(value):
    return f"{round(value):,}".replace(",", " ") + " ₽"


def analyze_business(data):
    clients = float(data.get("clients_per_month", 0))
    check = float(data.get("average_check", 0))
    margin_pct = float(data.get("margin_percent", 0))
    fixed = float(data.get("fixed_costs", 0))
    repeat_pct = float(data.get("return_rate_percent", 0))
    if min(clients, check, margin_pct, fixed, repeat_pct) < 0 or margin_pct > 100 or repeat_pct > 100:
        raise ValueError("Проверьте значения: расходы и показатели не могут быть отрицательными, проценты — выше 100.")
    revenue = clients * check
    direct = revenue * (1 - margin_pct / 100)
    gross = revenue - direct
    profit = gross - fixed
    scenarios = {}
    for key, n, c, m in [("clients_10", clients * 1.1, check, margin_pct), ("check_10", clients, check * 1.1, margin_pct), ("repeat_pp10", clients, check, margin_pct), ("margin_5pp", clients, check, min(100, margin_pct + 5))]:
        rev = n*c
        gp = rev*m/100
        scenarios[key] = {"revenue": rev, "direct_costs": rev-gp, "gross_profit": gp, "estimated_profit": gp-fixed}
    goals = data.get("goals", {})
    current = {"return_rate_percent": repeat_pct, "margin_percent": margin_pct, "average_check": check, "revenue": revenue, "estimated_profit": profit}
    comparisons = {}
    for k, v in current.items():
        target = goals.get(k)
        if target is not None:
            target = float(target)
            comparisons[k] = {"current": v, "target": target, "gap": target-v, "achieved": v >= target}
    return {"revenue": revenue, "direct_costs": direct, "gross_profit": gross, "margin_percent": margin_pct,
            "fixed_costs": fixed, "estimated_profit": profit, "return_rate_percent": repeat_pct,
            "average_check": check, "scenarios": scenarios, "goals": comparisons}
