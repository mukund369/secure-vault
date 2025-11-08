import os
import sys
import pyotp
import qrcode
from io import BytesIO
import base64
from flask import Flask, render_template
from dotenv import load_dotenv
from models import db, User

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///instance/secure_vault.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')

# Initialize database
db.init_app(app)

def get_admin_user():
    """Get the admin user from the database"""
    with app.app_context():
        admin = User.query.filter_by(is_admin=True).first()
        return admin

def generate_qr_code(admin):
    """Generate QR code for admin OTP setup"""
    if not admin:
        return None, "No admin user found in the database."
    
    if not admin.otp_secret:
        return None, "Admin user does not have an OTP secret."
    
    # Generate the OTP URI
    totp_uri = pyotp.totp.TOTP(admin.otp_secret).provisioning_uri(
        name=admin.email,
        issuer_name="Secure Vault"
    )
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(totp_uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for display
    buffered = BytesIO()
    img.save(buffered)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return img_str, None

@app.route('/')
def index():
    """Display QR code for admin OTP setup"""
    admin = get_admin_user()
    
    if not admin:
        return "No admin user found. Please run init_db.py to create an admin user."
    
    qr_code, error = generate_qr_code(admin)
    
    if error:
        return error
    
    return render_template('admin_otp_setup.html', 
                          admin_username=admin.username,
                          admin_email=admin.email,
                          otp_secret=admin.otp_secret,
                          qr_code=qr_code)

if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Run on a different port to avoid conflict with main app 