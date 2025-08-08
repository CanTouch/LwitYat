from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
import os
from flask import session, redirect, url_for, flash
from werkzeug.utils import secure_filename
from flask import send_from_directory
from flask import abort

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'devkey')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///store.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload folder configuration
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Email config (to be set via environment variables or hardcoded for dev)
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'localhost')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 8025))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', False)
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['ADMINS'] = os.environ.get('ADMINS', 'admin@example.com').split(',')  # Default admin email

# Extensions
mail = Mail(app)
login_manager = LoginManager(app)
login_manager.login_view = 'admin_login'

from models import db, Product, Category, Order, OrderItem, AdminUser
from forms import OrderForm, AdminLoginForm, ProductForm, CategoryForm
from flask_login import login_user, logout_user, login_required, current_user
from flask import request, render_template

# Initialize db with app
db.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return AdminUser.query.get(int(user_id))

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    form = AdminLoginForm()
    if form.validate_on_submit():
        user = AdminUser.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for('admin_dashboard'))
        flash('Invalid username or password')
    return render_template('admin/login.html', form=form)

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    products = Product.query.all()
    categories = Category.query.all()
    orders = Order.query.order_by(Order.timestamp.desc()).limit(10).all()
    return render_template('admin/dashboard.html', products=products, categories=categories, orders=orders)

@app.route('/admin/products', methods=['GET', 'POST'])
@login_required
def admin_products():
    form = ProductForm()
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        image_filename = None
        if form.image.data:
            try:
                image = form.image.data
                filename = secure_filename(image.filename)
                # Ensure upload folder exists
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image.save(image_path)
                image_filename = filename
            except Exception as e:
                flash(f'Error saving image: {str(e)}')
                return redirect(url_for('admin_products'))
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            discount_price=form.discount_price.data if form.discount_price.data else None,
            category_id=form.category.data,
            image_filename=image_filename
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!')
        return redirect(url_for('admin_products'))
    products = Product.query.all()
    return render_template('admin/products.html', form=form, products=products)

@app.route('/admin/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.discount_price = form.discount_price.data if form.discount_price.data else None
        product.category_id = form.category.data
        
        # Handle image upload
        if form.image.data:
            try:
                image = form.image.data
                filename = secure_filename(image.filename)
                # Ensure upload folder exists
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image.save(image_path)
                
                # Delete old image if exists
                if product.image_filename:
                    old_image_path = os.path.join(app.config['UPLOAD_FOLDER'], product.image_filename)
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                
                product.image_filename = filename
            except Exception as e:
                flash(f'Error saving image: {str(e)}')
                return redirect(url_for('edit_product', product_id=product_id))
        
        db.session.commit()
        flash('Product updated successfully!')
        return redirect(url_for('admin_products'))
    return render_template('admin/edit_product.html', form=form, product=product)

@app.route('/admin/products/delete/<int:product_id>', methods=['POST'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    # Delete image file if exists
    if product.image_filename:
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], product.image_filename)
        if os.path.exists(image_path):
            os.remove(image_path)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!')
    return redirect(url_for('admin_products'))

@app.route('/admin/categories', methods=['GET', 'POST'])
@login_required
def admin_categories():
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(name=form.name.data)
        db.session.add(category)
        db.session.commit()
        flash('Category added successfully!')
        return redirect(url_for('admin_categories'))
    categories = Category.query.all()
    return render_template('admin/categories.html', form=form, categories=categories)

@app.route('/admin/orders')
@login_required
def admin_orders():
    orders = Order.query.order_by(Order.timestamp.desc()).all()
    return render_template('admin/orders.html', orders=orders)

def get_cart():
    return session.get('cart', {})

def save_cart(cart):
    session['cart'] = cart

@app.route('/')
def index():
    search = request.args.get('search', '')
    category_id = request.args.get('category', type=int)
    categories = Category.query.all()
    products_query = Product.query
    if search:
        products_query = products_query.filter(Product.name.ilike(f'%{search}%'))
    if category_id:
        products_query = products_query.filter_by(category_id=category_id)
    products = products_query.all()
    # Attach image_url for each product
    for product in products:
        if getattr(product, 'image_filename', None):
            product.image_url = url_for('uploaded_file', filename=product.image_filename)
        else:
            product.image_url = None
    return render_template('index.html', products=products, categories=categories, search=search, category_id=category_id)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    cart = get_cart()
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    save_cart(cart)
    flash('Product added to cart!')
    return redirect(request.referrer or url_for('index'))

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    cart = get_cart()
    if str(product_id) in cart:
        del cart[str(product_id)]
        save_cart(cart)
        flash('Product removed from cart!')
    return redirect(url_for('cart'))

@app.route('/cart')
def cart():
    cart = get_cart()
    items = []
    total = 0
    for pid, qty in cart.items():
        product = Product.query.get(int(pid))
        if product:
            effective_price = product.discount_price if product.discount_price is not None else product.price
            items.append({'product': product, 'quantity': qty, 'subtotal': effective_price * qty})
            total += effective_price * qty
    return render_template('cart.html', items=items, total=total)

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    from email_utils import send_email
    cart = get_cart()
    items = []
    total = 0
    for pid, qty in cart.items():
        product = Product.query.get(int(pid))
        if product:
            effective_price = product.discount_price if product.discount_price is not None else product.price
            items.append({'product': product, 'quantity': qty, 'subtotal': effective_price * qty})
            total += effective_price * qty
    if not items:
        flash('Your cart is empty.')
        return redirect(url_for('cart'))
    form = OrderForm()
    if form.validate_on_submit():
        order = Order(
            customer_name=form.customer_name.data,
            customer_phone=form.customer_phone.data,
            customer_location=form.customer_location.data,
            delivery_time=form.delivery_time.data
        )
        for item in items:
            order.items.append(OrderItem(product_id=item['product'].id, quantity=item['quantity']))
        db.session.add(order)
        db.session.commit()
        
        # Send email to all admins (only if ADMINS is configured)
        if app.config['ADMINS'] and app.config['ADMINS'][0]:
            try:
                subject = 'New Order Received'
                text_body = f"New order from {order.customer_name}\nPhone: {order.customer_phone}\nLocation: {order.customer_location}\nDelivery Time: {order.delivery_time}\n\nItems:\n" + '\n'.join([f"- {item['product'].name} x {item['quantity']}" for item in items]) + f"\nTotal: ${total:.2f}"
                send_email(subject, app.config['ADMINS'], text_body)
            except Exception as e:
                # Log the error but don't fail the order
                print(f"Email sending failed: {e}")
        
        session['cart'] = {}
        flash('Order placed successfully! We will contact you soon.')
        return redirect(url_for('index'))
    return render_template('checkout.html', form=form, items=items, total=total)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False, host='0.0.0.0')  # Changed for production 