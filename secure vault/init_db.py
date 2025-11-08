import os
from dotenv import load_dotenv
from flask import Flask
from models import db, User, File, FileShare, AuditLog
import getpass

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///secure_vault.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def init_database():
    """Initialize the database with all tables"""
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            # Create admin user
            admin = User(
                username='admin',
                email='admin@example.com',
                is_admin=True,
                is_approved=True
            )
            admin.set_password('admin123')  # Set a default password
            admin.generate_otp_secret()  # Generate OTP secret
            
            db.session.add(admin)
            db.session.commit()
            
            print("Admin user created with username 'admin' and password 'admin123'")
        else:
            print("Admin user already exists")
        
        print("Database initialized successfully!")

if __name__ == "__main__":
    init_database() 