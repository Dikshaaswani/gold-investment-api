import os
import sqlite3
import uuid
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

DATABASE_FILE = 'gold_purchases.db'

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database and creates the table if it doesn't exist."""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS purchases (
            transaction_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            amount_inr REAL NOT NULL,
            gold_price_per_gram REAL NOT NULL,
            gold_quantity_grams REAL NOT NULL,
            purchase_timestamp TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Hardcoded gold price (in INR per gram).
# In a real app, you would fetch this from a live API.
LIVE_GOLD_PRICE_PER_GRAM = 7200.50

@app.route('/purchase_gold', methods=['POST'])
def purchase_gold():
    data = request.get_json()
    if not data or 'user_id' not in data or 'amount_inr' not in data:
        return jsonify({"error": "Invalid request. 'user_id' and 'amount_inr' are required."}), 400
        
    try:
        user_id = data['user_id']
        amount_inr = float(data['amount_inr'])

        if amount_inr < 10:
             return jsonify({"error": "Minimum purchase amount is ₹10."}), 400

        # Calculate gold quantity based on the live price
        gold_quantity_grams = round(amount_inr / LIVE_GOLD_PRICE_PER_GRAM, 6)
        
        # Generate a unique transaction ID
        transaction_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()

        # Save to database
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO purchases (transaction_id, user_id, amount_inr, gold_price_per_gram, gold_quantity_grams, purchase_timestamp) VALUES (?, ?, ?, ?, ?, ?)',
            (transaction_id, user_id, amount_inr, LIVE_GOLD_PRICE_PER_GRAM, gold_quantity_grams, timestamp)
        )
        conn.commit()
        conn.close()

        # Success response
        success_message = f"Congratulations, {user_id}! You have successfully purchased {gold_quantity_grams} grams of Digital Gold for ₹{amount_inr}."
        return jsonify({
            "status": "success",
            "message": success_message,
            "transaction_id": transaction_id,
            "user_id": user_id,
            "amount_paid": amount_inr,
            "gold_purchased_grams": gold_quantity_grams
        })

    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

if __name__ == '__main__':
    init_db()  # Ensure the database and table are created when the app starts
    # This block is configured for deployment.
    port = int(os.environ.get('PORT', 5002))
    app.run(debug=False, host='0.0.0.0', port=port)
