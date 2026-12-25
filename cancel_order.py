import re
import json

def cancel_order(input: dict, orders: dict) -> dict:
    """Cancel an eligible order. Validation order follows the assignment rules."""
    order_id = input.get("order_id")
    reason = input.get("reason")

    # 1. Validate required fields and formats before looking up the order.
    if (
        not isinstance(order_id, str)
        or not re.fullmatch(r"ORD-\d{5}", order_id)
        or not isinstance(reason, str)
        or not reason.strip()
    ):
        return {
            "isError": True,
            "code": "INVALID_INPUT",
            "message": "Provide order_id in the format ORD- followed by exactly 5 digits, and provide a non-blank reason.",
            "next_step": "Correct order_id (for example, ORD-21456) and enter a reason containing at least one non-space character, then retry.",
            "retryable": False,
        }

    # 2. Check whether the order exists.
    if order_id not in orders:
        return {
            "isError": True,
            "code": "NOT_FOUND",
            "message": f"Order {order_id} does not exist.",
            "next_step": "Check the order_id against the available order records and retry with an existing order ID.",
            "retryable": False,
        }

    # 3. Check current status.
    current_status = orders[order_id]["status"]
    if current_status == "cancelled":
        return {
            "isError": True,
            "code": "ALREADY_CANCELLED",
            "message": f"Order {order_id} is already cancelled.",
            "next_step": "Do not retry cancellation; inform the requester that this order is already cancelled.",
            "retryable": False,
        }

    if current_status in ("shipped", "delivered"):
        return {
            "isError": True,
            "code": "NOT_CANCELLABLE",
            "message": f"Order {order_id} has status '{current_status}' and cannot be cancelled.",
            "next_step": f"Do not retry cancellation; explain that the order is already {current_status} and use the applicable return or support process.",
            "retryable": False,
        }

    # 4. Cancel eligible orders.
    if current_status in ("pending", "processing"):
        orders[order_id]["status"] = "cancelled"
        return {"order_id": order_id, "status": "cancelled"}

    # Defensive handling for an unexpected status not covered by the rules.
    return {
        "isError": True,
        "code": "NOT_CANCELLABLE",
        "message": f"Order {order_id} has unsupported status '{current_status}' and cannot be cancelled.",
        "next_step": "Check the order status and handle it through the applicable order-management process.",
        "retryable": False,
    }


if __name__ == "__main__":
    orders = {
        "ORD-96372": {"customer": "Rana Pharma", "status": "delivered"},
        "ORD-62311": {"customer": "Desai Motors", "status": "shipped"},
        "ORD-81294": {"customer": "Trivedi Steel", "status": "cancelled"},
        "ORD-65449": {"customer": "Vyas Books", "status": "pending"},
        "ORD-21456": {"customer": "Shah Electronics", "status": "processing"},
    }

    calls = [
        {"reason": "Wrong item"},
        {"order_id": "ORD-21456", "reason": "Price too high"},
        {"order_id": "ord21456", "reason": "Address change"},
        {"order_id": "ORD-81294", "reason": "Duplicate request"},
        {"order_id": "ORD-62311", "reason": "   "},
        {"order_id": "ORD-65449", "reason": "Customer ordered twice"},
        {"order_id": "ORD-16293", "reason": "Not needed"},
        {"order_id": "ORD-96372", "reason": "Late delivery"},
    ]

    for index, call in enumerate(calls, start=1):
        print(f"Call {index}: {json.dumps(call)}")
        print(json.dumps(cancel_order(call, orders)))
