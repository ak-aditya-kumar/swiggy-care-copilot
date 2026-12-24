import pandas as pd

orders = pd.read_csv("data/processed/orders_clean.csv")

def get_order_details(order_id):
    row = orders[orders["order_id"] == order_id]
    if row.empty:
        return {"error": "Order not found"}
    r = row.iloc[0]
    return {
        "order_id": r["order_id"],
        "customer_id": r["customer_id"],
        "city": r["city"],
        "order_value_inr": float(r["order_value_inr"]),
        "delay_min": int(r["delay_min"]),
        "is_late": int(r["is_late"]),
        "refund_requested": int(r["refund_requested"]),
    }

if __name__ == "__main__":
    print(get_order_details("ORD001627"))
    print(get_order_details("GALAT123"))
    
def check_delay_compensation(delay_min):
    if delay_min >= 60:
        return {"delay_min": delay_min, "compensation_inr": 100}
    if delay_min >= 30:
        return {"delay_min": delay_min, "compensation_inr": 50}
    return {"delay_min": delay_min, "compensation_inr": 0}

print(check_delay_compensation(24))
print(check_delay_compensation(45))
print(check_delay_compensation(75))
def predict_refund_risk(order_id):
    order = get_order_details(order_id)
    if "error" in order:
        return order
    score = 0.05
    if order["delay_min"] >= 60:
        score += 0.50
    elif order["delay_min"] >= 30:
        score += 0.30
    elif order["delay_min"] >= 15:
        score += 0.15
    if order["refund_requested"] == 1:
        score += 0.30
    if order["order_value_inr"] >= 1000:
        score += 0.10
    score = min(score, 0.95)
    level = "high" if score >= 0.60 else "medium" if score >= 0.30 else "low"
    return {"order_id": order_id, "refund_risk_score": round(score, 2), "risk_level": level}

print(predict_refund_risk("ORD001627"))
def escalate_to_human(order_id, reason):
    return {
        "order_id": order_id,
        "escalated": True,
        "reason": reason,
        "assigned_to": "human_support",
        "priority": "high",
        "message": "A human agent will contact the customer shortly."
    }

print(escalate_to_human("ORD001627", "Customer asking for full refund"))