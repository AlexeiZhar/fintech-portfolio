import os
import requests
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from models import db, Company

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///auth.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://localhost:5001')
APPLICATION_SERVICE_URL = os.getenv('APPLICATION_SERVICE_URL', 'http://localhost:5002')

@app.route('/')
def index():
    if 'company_id' in session:
        return redirect(url_for('profile'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        inn = request.form['inn']
        company_name = request.form['company_name']
        email = request.form['email']
        password = request.form['password']

        if not inn or not company_name or not email or not password:
            return 'Все поля обязательны', 400

        if Company.query.filter_by(inn=inn).first():
            return 'Компания с таким ИНН уже зарегистрирована', 400
        if Company.query.filter_by(email=email).first():
            return 'Компания с таким email уже зарегистрирована', 400

        new_company = Company(inn=inn, company_name=company_name, email=email, password=password)
        db.session.add(new_company)
        db.session.commit()
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        company = Company.query.filter_by(email=email).first()
        if company and company.check_password(password):
            session['company_id'] = company.id
            session['company_name'] = company.company_name
            return redirect(url_for('profile'))
        return 'Неверный email или пароль', 401
    return render_template('login.html')

@app.route('/profile')
def profile():
    if 'company_id' not in session:
        return redirect(url_for('login'))
    return render_template('profile.html', company_name=session['company_name'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/products')
def products_list():
    try:
        resp = requests.get(f'{PRODUCT_SERVICE_URL}/api/products')
        products = resp.json()
    except:
        products = []
    return render_template('products.html', products=products)

@app.route('/products/<slug>')
def product_detail(slug):
    try:
        resp = requests.get(f'{PRODUCT_SERVICE_URL}/api/products/{slug}')
        if resp.status_code == 200:
            product = resp.json()
        else:
            product = None
    except:
        product = None
    return render_template('product_detail.html', product=product)

@app.route('/api/apply', methods=['POST'])
def apply_for_product():
    if 'company_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json()
    data['company_id'] = session['company_id']

    try:
        resp = requests.post(f'{APPLICATION_SERVICE_URL}/api/applications', json=data)
        if resp.status_code == 201:
            return jsonify(resp.json()), 201
        else:
            return jsonify({'error': 'Application service error'}), resp.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/company/<int:company_id>', methods=['GET'])
def api_get_company(company_id):
    company = Company.query.get(company_id)
    if company:
        return jsonify({'id': company.id, 'inn': company.inn, 'company_name': company.company_name, 'email': company.email})
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)