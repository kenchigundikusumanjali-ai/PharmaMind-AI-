from datetime import datetime
from uuid import uuid4

from backend.database import get_connection


def checkout_cart(cart_items, tax_rate=0.1):
    if not isinstance(cart_items, list) or not cart_items:
        raise ValueError('Cart items must be a non-empty list')

    conn = get_connection()
    subtotal = 0.0
    invoice_items = []

    for item in cart_items:
        medicine_id = item.get('medicine_id')
        quantity = item.get('quantity', 1)
        if not medicine_id or not isinstance(quantity, int) or quantity <= 0:
            conn.close()
            raise ValueError('Each item requires a valid medicine_id and positive quantity')

        medicine = conn.execute('SELECT * FROM medicines WHERE id = ?', (medicine_id,)).fetchone()
        if not medicine:
            conn.close()
            raise ValueError(f'Invalid medicine id: {medicine_id}')
        if medicine['stock'] < quantity:
            conn.close()
            raise ValueError(f'Insufficient stock for {medicine["name"]}')

        line_total = float(medicine['price']) * quantity
        subtotal += line_total
        invoice_items.append({
            'medicine_id': medicine_id,
            'medicine_name': medicine['name'],
            'quantity': quantity,
            'unit_price': float(medicine['price']),
            'line_total': round(line_total, 2),
        })

    tax = round(subtotal * tax_rate, 2)
    grand_total = round(subtotal + tax, 2)
    invoice_number = f'INV-{uuid4().hex[:8].upper()}'
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    invoice_cursor = conn.execute(
        'INSERT INTO invoices (invoice_number, subtotal, tax, grand_total, created_at) VALUES (?, ?, ?, ?, ?)',
        (invoice_number, round(subtotal, 2), tax, grand_total, created_at),
    )
    invoice_id = invoice_cursor.lastrowid

    for item in invoice_items:
        conn.execute(
            'INSERT INTO invoice_items (invoice_id, medicine_id, medicine_name, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?, ?)',
            (invoice_id, item['medicine_id'], item['medicine_name'], item['quantity'], item['unit_price'], item['line_total']),
        )
        conn.execute(
            'UPDATE medicines SET stock = stock - ? WHERE id = ?',
            (item['quantity'], item['medicine_id']),
        )
        conn.execute(
            'INSERT INTO sales (medicine_name, quantity, price, sale_date) VALUES (?, ?, ?, ?)',
            (item['medicine_name'], item['quantity'], item['line_total'], created_at.split(' ')[0]),
        )

    conn.commit()
    conn.close()

    return {
        'success': True,
        'invoice_number': invoice_number,
        'subtotal': round(subtotal, 2),
        'tax': tax,
        'grand_total': grand_total,
        'message': 'Checkout completed successfully',
    }
