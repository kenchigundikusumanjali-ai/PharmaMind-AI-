import os
import tempfile
import unittest
from pathlib import Path

from backend.app import app
from backend.database import DB_PATH as DEFAULT_DB_PATH
from backend.database import get_connection, init_db, seed_data


class CheckoutFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        import backend.database as db_module
        db_module.DB_PATH = Path(self.temp_db.name)
        init_db()
        seed_data()
        self.client = app.test_client()

    def tearDown(self):
        if os.path.exists(Path(self.temp_db.name)):
            os.remove(Path(self.temp_db.name))

    def test_checkout_endpoint_creates_invoice_and_updates_stock(self):
        response = self.client.post('/api/checkout', json={
            'items': [
                {'medicine_id': 1, 'quantity': 2},
                {'medicine_id': 2, 'quantity': 1}
            ],
            'tax_rate': 0.1
        })

        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload['success'])
        self.assertIn('invoice_number', payload)
        self.assertEqual(payload['grand_total'], 24.75)

        conn = get_connection()
        stock = conn.execute('SELECT stock FROM medicines WHERE id = 1').fetchone()[0]
        conn.close()
        self.assertEqual(stock, 148)


if __name__ == '__main__':
    unittest.main()
