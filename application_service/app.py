from flask import Flask, request, jsonify
from models import db, Application

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///applications.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/api/applications', methods=['POST'])
def create_application():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No input data provided'}), 400

    required_fields = ['company_id', 'product_slug', 'contact_name', 'contact_phone']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing field {field}'}), 400

    # Проверка на пустые строки (добавлено с правильными отступами)
    if not data['contact_name'].strip() or not data['contact_phone'].strip():
        return jsonify({'error': 'Contact name and phone are required'}), 400

    app_entry = Application(
        company_id=data['company_id'],
        product_slug=data['product_slug'],
        contact_name=data['contact_name'],
        contact_phone=data['contact_phone']
    )
    db.session.add(app_entry)
    db.session.commit()

    return jsonify({'message': 'Application created', 'id': app_entry.id}), 201

@app.route('/api/applications', methods=['GET'])
def get_applications():
    apps = Application.query.all()
    return jsonify([{
        'id': a.id,
        'company_id': a.company_id,
        'product_slug': a.product_slug,
        'contact_name': a.contact_name,
        'contact_phone': a.contact_phone,
        'created_at': a.created_at.isoformat()
    } for a in apps])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)