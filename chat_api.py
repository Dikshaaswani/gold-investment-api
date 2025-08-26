import os
from flask import Flask, request, jsonify

app = Flask(__name__)

def is_gold_investment_query(query):
    """Checks if the user's query is related to gold investment."""
    keywords = ['gold', 'sona', 'invest', 'buy', 'purchase']
    # Check if any keyword is present in the lowercased query
    return any(keyword in query.lower() for keyword in keywords)

@app.route('/chat', methods=['POST'])
def handle_chat():
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "Invalid request. 'query' is required."}), 400

    user_query = data['query']

    if is_gold_investment_query(user_query):
        # The answer and the "nudge"
        response_text = (
            "That's a great question! Gold is often seen as a safe-haven asset, "
            "especially during economic uncertainty. It can be a good way to diversify your portfolio. "
            "Would you like to buy some Digital Gold instantly? You can start with as little as ₹10."
        )
        return jsonify({"answer": response_text, "action": "prompt_purchase"})
    else:
        # If the query is not about gold
        response_text = "I'm sorry, I can currently only assist with questions related to gold investment."
        return jsonify({"answer": response_text, "action": "none"})

if __name__ == '__main__':
    # This block is configured for deployment.
    # It uses the PORT environment variable provided by the server (like Render).
    # It defaults to 5001 for local testing if the variable isn't set.
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=False, host='0.0.0.0', port=port)
