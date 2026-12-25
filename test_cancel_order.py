import unittest
from cancel_order import cancel_order

class CancelOrderTests(unittest.TestCase):
    def setUp(self):
        self.orders = {
            "ORD-96372": {"customer": "Rana Pharma", "status": "delivered"},
            "ORD-62311": {"customer": "Desai Motors", "status": "shipped"},
            "ORD-81294": {"customer": "Trivedi Steel", "status": "cancelled"},
            "ORD-65449": {"customer": "Vyas Books", "status": "pending"},
            "ORD-21456": {"customer": "Shah Electronics", "status": "processing"},
        }

    def test_missing_order_id(self):
        result = cancel_order({"reason": "Wrong item"}, self.orders)
        self.assertEqual(result["code"], "INVALID_INPUT")

    def test_invalid_order_id_format(self):
        result = cancel_order({"order_id": "ord21456", "reason": "Address change"}, self.orders)
        self.assertEqual(result["code"], "INVALID_INPUT")

    def test_blank_reason_checked_before_status(self):
        result = cancel_order({"order_id": "ORD-62311", "reason": "   "}, self.orders)
        self.assertEqual(result["code"], "INVALID_INPUT")

    def test_unknown_order(self):
        result = cancel_order({"order_id": "ORD-16293", "reason": "Not needed"}, self.orders)
        self.assertEqual(result["code"], "NOT_FOUND")

    def test_already_cancelled(self):
        result = cancel_order({"order_id": "ORD-81294", "reason": "Duplicate request"}, self.orders)
        self.assertEqual(result["code"], "ALREADY_CANCELLED")

    def test_shipped_order(self):
        result = cancel_order({"order_id": "ORD-62311", "reason": "Wrong item"}, self.orders)
        self.assertEqual(result["code"], "NOT_CANCELLABLE")
        self.assertIn("shipped", result["message"])

    def test_delivered_order(self):
        result = cancel_order({"order_id": "ORD-96372", "reason": "Late delivery"}, self.orders)
        self.assertEqual(result["code"], "NOT_CANCELLABLE")
        self.assertIn("delivered", result["message"])

    def test_processing_order_is_cancelled(self):
        result = cancel_order({"order_id": "ORD-21456", "reason": "Price too high"}, self.orders)
        self.assertEqual(result, {"order_id": "ORD-21456", "status": "cancelled"})
        self.assertEqual(self.orders["ORD-21456"]["status"], "cancelled")

    def test_pending_order_is_cancelled(self):
        result = cancel_order({"order_id": "ORD-65449", "reason": "Customer ordered twice"}, self.orders)
        self.assertEqual(result, {"order_id": "ORD-65449", "status": "cancelled"})
        self.assertEqual(self.orders["ORD-65449"]["status"], "cancelled")

if __name__ == "__main__":
    unittest.main(verbosity=2)
