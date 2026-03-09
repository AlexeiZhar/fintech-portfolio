from flask import Flask, jsonify
from products_data import products

app = Flask(__name__)

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify(products)

@app.route('/api/products/<slug>', methods=['GET'])
def get_product(slug):
    product = next((p for p in products if p['slug'] == slug), None)
    if product:
        return jsonify(product)
    return jsonify({'error': 'Product not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)