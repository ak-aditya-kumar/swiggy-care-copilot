import re
from tools import get_order_details, check_delay_compensation, predict_refund_risk, escalate_to_human

def run_agent(message):
    print("\nCustomer:", message)
    match = re.search(r"ORD\d+", message.upper())
    if not match:
        return "Please share your order ID, like ORD001627."
    order_id = match.group()
    order = get_order_details(order_id)
    print("Tool called: get_order_details ->", order)
    if "error" in order:
        return "Sorry, this order ID was not found."
    text = message.lower()
    if "human" in text or "agent" in text or "manager" in text:
        result = escalate_to_human(order_id, "Customer asked for a human")
        print("Tool called: escalate_to_human ->", result)
        return result["message"]
    if "refund" in text:
        risk = predict_refund_risk(order_id)
        print("Tool called: predict_refund_risk ->", risk)
        comp = check_delay_compensation(order["delay_min"])
        print("Tool called: check_delay_compensation ->", comp)
        if risk["risk_level"] == "high":
            result = escalate_to_human(order_id, "High refund risk")
            print("Tool called: escalate_to_human ->", result)
            return "Your case needs a human agent. " + result["message"]
        return f"Your order was {order['delay_min']} minutes late. You are eligible for Rs {comp['compensation_inr']} compensation."
    if "late" in text or "delay" in text or "where" in text:
        comp = check_delay_compensation(order["delay_min"])
        print("Tool called: check_delay_compensation ->", comp)
        return f"Your order from {order['city']} was {order['delay_min']} minutes late. Compensation: Rs {comp['compensation_inr']}."
    return f"Your order {order_id} is from {order['city']}, value Rs {order['order_value_inr']}."

if __name__ == "__main__":
    print("Agent:", run_agent("My order ORD001627 is very late"))
    print("Agent:", run_agent("I want a refund for ORD001627"))
    print("Agent:", run_agent("Connect me to a human for ORD001627"))
    
print("\n--- Chat started. Type exit to stop ---")
while True:
    msg = input("You: ")
    if msg.lower() == "exit":
        break
    print("Agent:", run_agent(msg))