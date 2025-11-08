import os
import sqlite3
from flask import Flask
from models import db, User, File, FileShare, AuditLog

# Create a Flask app
app = Flask(__name__)

# Try both possible database locations
possible_db_paths = [
    'sqlite:///secure_vault.db',
    'sqlite:///instance/secure_vault.db'
]

# Function to check if a database file exists
def db_exists(db_path):
    path = db_path.replace('sqlite:///', '')
    if not os.path.isabs(path):
        path = os.path.join(os.getcwd(), path)
    return os.path.exists(path)

# Find the existing database
for db_path in possible_db_paths:
    if db_exists(db_path):
        app.config['SQLALCHEMY_DATABASE_URI'] = db_path
        print(f"Found database at: {db_path}")
        break
else:
    # Default to the first path if no database is found
    app.config['SQLALCHEMY_DATABASE_URI'] = possible_db_paths[0]
    print(f"No existing database found. Will create at: {possible_db_paths[0]}")

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def fix_database():
    with app.app_context():
        # Backup existing users
        try:
            existing_users = User.query.all()
            user_backups = []
            for user in existing_users:
                user_backups.append({
                    'username': user.username,
                    'email': user.email,
                    'password_hash': user.password_hash,
                    'otp_secret': user.otp_secret,
                    'is_admin': user.is_admin,
                    'is_approved': user.is_approved
                })
            print(f"Backed up {len(user_backups)} users")
        except Exception as e:
            print(f"Error backing up users: {e}")
            user_backups = []
        
        # Drop all tables and recreate them
        print("Dropping all tables...")
        db.drop_all()
        
        print("Creating all tables with updated schema...")
        db.create_all()
        
        # Restore users from backup
        if user_backups:
            print("Restoring users...")
            for user_data in user_backups:
                user = User(
                    username=user_data['username'],
                    email=user_data['email'],
                    password_hash=user_data['password_hash'],
                    otp_secret=user_data['otp_secret'],
                    is_admin=user_data['is_admin'],
                    is_approved=user_data['is_approved']
                )
                db.session.add(user)
            
            db.session.commit()
            print(f"Restored {len(user_backups)} users")
        
        # Ensure admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("Creating admin user...")
            admin = User(
                username='admin',
                email='admin@example.com',
                is_admin=True,
                is_approved=True
            )
            admin.set_password('admin123')
            admin.generate_otp_secret()
            
            db.session.add(admin)
            db.session.commit()
            print("Admin user created")
        
        print("Database fixed successfully!")

if __name__ == "__main__":
    fix_database() 