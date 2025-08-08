from app import app, db
from models import AdminUser, Category, Product

def setup_database():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create default admin user
        admin = AdminUser.query.filter_by(username='admin').first()
        if not admin:
            admin = AdminUser(username='admin', email='admin@example.com')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")
        
        # Create some sample categories
        categories = ['Pre-rolls', 'Buds', 'Rolling Papers', 'Accessories']
        for cat_name in categories:
            cat = Category.query.filter_by(name=cat_name).first()
            if not cat:
                cat = Category(name=cat_name)
                db.session.add(cat)
        
        db.session.commit()
        print("Sample categories created")
        
        # Create some sample products
        sample_products = [
            {'name': 'Sativa Pre-roll', 'description': 'Premium sativa strain pre-roll', 'price': 15.00, 'category': 'Pre-rolls'},
            {'name': 'Indica Buds', 'description': 'High-quality indica buds', 'price': 25.00, 'category': 'Buds'},
            {'name': 'Rolling Papers', 'description': 'Premium rolling papers pack', 'price': 5.00, 'category': 'Rolling Papers'},
            {'name': 'Grinder', 'description': 'Metal grinder for herbs', 'price': 20.00, 'category': 'Accessories'},
        ]
        
        for product_data in sample_products:
            cat = Category.query.filter_by(name=product_data['category']).first()
            if cat:
                product = Product.query.filter_by(name=product_data['name']).first()
                if not product:
                    product = Product(
                        name=product_data['name'],
                        description=product_data['description'],
                        price=product_data['price'],
                        category_id=cat.id
                    )
                    db.session.add(product)
        
        db.session.commit()
        print("Sample products created")
        print("Database setup complete!")

if __name__ == '__main__':
    setup_database() 