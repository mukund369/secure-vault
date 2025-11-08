import os
from datetime import datetime, timedelta, timezone
from flask import Flask, render_template, redirect, url_for, flash, request, send_file, session, jsonify, after_this_request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import pyotp
import qrcode
from io import BytesIO, StringIO
import base64
import jwt
from functools import wraps
import socket

from models import db, User, File, AuditLog, FileShare
from forms import RegistrationForm, LoginForm, OTPForm, FileUploadForm, FileShareForm, TextCryptoForm, FileCryptoForm
from utils import encrypt_file, decrypt_file, allowed_file, encrypt_text, decrypt_text, encrypt_file_with_password, decrypt_file_with_password

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI', 'sqlite:///secure_vault.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'encrypted_files')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# JWT Secret Key (should be the same as SECRET_KEY for simplicity)
JWT_SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION = 3600  # 1 hour

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            is_admin=False,
            is_approved=False
        )
        user.set_password(form.password.data)
        # Don't generate OTP secret during registration
        # It will be generated during the OTP setup process
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please wait for admin approval.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_approved:
                flash('Your account is pending approval by an admin.', 'warning')
                return redirect(url_for('login'))
            
            # Check if user has OTP set up
            if not user.otp_secret:
                # Store user ID in session for OTP setup
                session['user_id_for_setup'] = user.id
                flash('You need to set up two-factor authentication first.', 'info')
                return redirect(url_for('setup_otp'))
            
            # Store user ID in session for OTP verification
            session['user_id'] = user.id
            
            return redirect(url_for('verify_otp'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    # Check if we have user_id in session (from login)
    user_id = session.get('user_id')
    
    # Check if we have user_id_for_setup in session (from OTP setup)
    user_id_for_setup = session.get('user_id_for_setup')
    
    # Check if this is an OTP setup verification
    is_setup = session.get('is_setup', False)
    
    # Determine which user ID to use
    if user_id:
        user = User.query.get(user_id)
    elif user_id_for_setup:
        user = User.query.get(user_id_for_setup)
    else:
        flash('Please log in first', 'danger')
        return redirect(url_for('login'))
    
    if not user:
        flash('User not found', 'danger')
        return redirect(url_for('login'))
    
    form = OTPForm()
    if form.validate_on_submit():
        totp = pyotp.TOTP(user.otp_secret)
        
        if totp.verify(form.otp_code.data):
            login_user(user)
            
            # Clear the session variables
            session.pop('user_id', None)
            session.pop('user_id_for_setup', None)
            session.pop('is_setup', None)
            
            # Log the login activity
            log = AuditLog(
                user_id=user.id,
                action='login' if not is_setup else 'setup OTP and login',
                timestamp=datetime.utcnow(),
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            if is_setup:
                flash('Two-factor authentication set up successfully!', 'success')
            else:
                flash('Login successful!', 'success')
                
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid OTP code', 'danger')
    
    return render_template('verify_otp.html', form=form, is_setup=is_setup)

@app.route('/setup-otp')
def setup_otp():
    # Check if we're setting up OTP for a user who just logged in
    user_id = session.get('user_id_for_setup')
    
    # If user is already logged in, use their info
    if current_user.is_authenticated:
        user = current_user
    # Otherwise, get the user from the session
    elif user_id:
        user = User.query.get(user_id)
        if not user:
            flash('User not found', 'danger')
            return redirect(url_for('login'))
    else:
        flash('Please log in first', 'danger')
        return redirect(url_for('login'))
    
    # Generate OTP secret if not already set
    if not user.otp_secret:
        user.generate_otp_secret()
        db.session.commit()
    
    # Generate QR code for OTP setup
    totp_uri = pyotp.totp.TOTP(user.otp_secret).provisioning_uri(
        name=user.email,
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
    
    # Set is_setup flag to true for the verify_otp route
    session['is_setup'] = True
    
    return render_template('user_otp_setup.html', 
                          username=user.username,
                          email=user.email,
                          otp_secret=user.otp_secret,
                          qr_code=img_str)

# Helper function to convert UTC time to local time
def utc_to_local(utc_dt):
    # Get the local timezone offset
    local_tz = datetime.now(timezone.utc).astimezone().tzinfo
    # Convert UTC time to local time
    return utc_dt.replace(tzinfo=timezone.utc).astimezone(local_tz)

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin:
        # Admin dashboard
        all_files = File.query.all()
        all_users = User.query.all()
        pending_users = User.query.filter_by(is_approved=False).all()
        
        # Convert UTC times to local times
        for file in all_files:
            if file.upload_date:
                file.upload_date = utc_to_local(file.upload_date)
        
        for user in all_users:
            if user.created_at:
                user.created_at = utc_to_local(user.created_at)
        
        for user in pending_users:
            if user.created_at:
                user.created_at = utc_to_local(user.created_at)
        
        return render_template('admin_dashboard.html', 
                              all_files=all_files, 
                              all_users=all_users, 
                              pending_users=pending_users)
    else:
        # Regular user dashboard - show all files
        own_files = File.query.filter_by(user_id=current_user.id).all()
        other_files = File.query.filter(File.user_id != current_user.id).all()
        
        # Convert UTC times to local times
        for file in own_files:
            if file.upload_date:
                file.upload_date = utc_to_local(file.upload_date)
        
        for file in other_files:
            if file.upload_date:
                file.upload_date = utc_to_local(file.upload_date)
        
        return render_template('user_dashboard.html', 
                             files=own_files, 
                             shared_files=other_files)

@app.route('/approve-user/<int:user_id>', methods=['POST'])
@login_required
def approve_user(user_id):
    if not current_user.is_admin:
        flash('You do not have permission to perform this action', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()
    
    flash(f'User {user.username} has been approved', 'success')
    return redirect(url_for('dashboard'))

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_file():
    # Get all users for sharing options
    all_users = []
    if current_user.is_admin:
        all_users = User.query.filter(User.id != current_user.id).all()
    else:
        all_users = User.query.filter(User.id != current_user.id, User.is_approved == True).all()
    
    form = FileUploadForm()
    form.share_with.choices = [(user.id, user.username) for user in all_users]
    
    if form.validate_on_submit():
        file = form.file.data
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            
            # Create a unique filename
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            unique_filename = f"{timestamp}_{filename}"
            
            # Save the file temporarily
            temp_path = os.path.join(os.getcwd(), 'temp', unique_filename)
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            file.save(temp_path)
            
            # Get file size before encryption
            file_size = os.path.getsize(temp_path)
            
            # Encrypt the file
            encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename + '.enc')
            encrypt_file(temp_path, encrypted_path, current_user.id)
            
            # Remove the temporary file
            os.remove(temp_path)
            
            # Save file info to database
            new_file = File(
                filename=filename,
                encrypted_filename=unique_filename + '.enc',
                user_id=current_user.id,
                upload_date=datetime.utcnow(),
                file_size=file_size,
                is_public=form.is_public.data
            )
            db.session.add(new_file)
            db.session.commit()
            
            # Handle file sharing
            if form.share_with.data:
                for user_id in form.share_with.data:
                    # Create file share for each selected user
                    file_share = FileShare(
                        file_id=new_file.id,
                        user_id=user_id,
                        shared_by=current_user.id
                    )
                    db.session.add(file_share)
            
            # Log the upload with sharing info
            share_info = "public" if form.is_public.data else f"shared with {len(form.share_with.data)} users"
            log = AuditLog(
                user_id=current_user.id,
                action=f'upload file: {filename} ({share_info})',
                timestamp=datetime.utcnow(),
                ip_address=request.remote_addr
            )
            db.session.add(log)
            db.session.commit()
            
            flash('File uploaded and encrypted successfully', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid file type', 'danger')
    
    return render_template('upload.html', form=form)

@app.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # All authenticated users can access files
    # Just check if the user is logged in (which is handled by @login_required)
    
    encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], file.encrypted_filename)
    
    # Create a temporary directory for decrypted files if it doesn't exist
    temp_dir = os.path.join(os.getcwd(), 'temp_decrypted')
    os.makedirs(temp_dir, exist_ok=True)
    
    # Decrypt the file to a temporary location
    decrypted_path = os.path.join(temp_dir, file.filename)
    decrypt_file(encrypted_path, decrypted_path, file.user_id)
    
    # Log the file access
    log = AuditLog(
        user_id=current_user.id,
        action=f'download file: {file.filename}',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    return send_file(decrypted_path, as_attachment=True, download_name=file.filename)

@app.route('/logout')
@login_required
def logout():
    # Log the logout activity
    log = AuditLog(
        user_id=current_user.id,
        action='logout',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/audit-logs')
@login_required
def audit_logs():
    if not current_user.is_admin:
        flash('You do not have permission to view audit logs', 'danger')
        return redirect(url_for('dashboard'))
    
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).all()
    return render_template('audit_logs.html', logs=logs)

@app.route('/delete-user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    # Only admins can delete users
    if not current_user.is_admin:
        flash('You do not have permission to perform this action', 'danger')
        return redirect(url_for('dashboard'))
    
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        flash('You cannot delete your own admin account', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Delete user's files
    files = File.query.filter_by(user_id=user_id).all()
    for file in files:
        # Delete the encrypted file from storage
        encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], file.encrypted_filename)
        if os.path.exists(encrypted_path):
            os.remove(encrypted_path)
        
        # Delete the file record from database
        db.session.delete(file)
    
    # Delete user's audit logs
    logs = AuditLog.query.filter_by(user_id=user_id).all()
    for log in logs:
        db.session.delete(log)
    
    # Log the deletion
    admin_log = AuditLog(
        user_id=current_user.id,
        action=f'deleted user: {user.username}',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(admin_log)
    
    # Delete the user
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User {username} has been deleted', 'success')
    return redirect(url_for('dashboard'))

@app.route('/reset-otp/<int:user_id>', methods=['POST'])
@login_required
def reset_otp(user_id):
    # Only admins can reset OTP
    if not current_user.is_admin:
        flash('You do not have permission to perform this action', 'danger')
        return redirect(url_for('dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    # Reset the OTP secret
    user.otp_secret = None
    db.session.commit()
    
    # Log the OTP reset
    log = AuditLog(
        user_id=current_user.id,
        action=f'reset OTP for user: {user.username}',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    # Admin resets someone's OTP
    flash(f'OTP for user {user.username} has been reset.', 'success')
    return redirect(url_for('dashboard'))

@app.route('/request-otp-reset', methods=['GET', 'POST'])
def request_otp_reset():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        
        if not username or not email:
            flash('Please provide both username and email', 'danger')
            return render_template('request_otp_reset.html')
        
        user = User.query.filter_by(username=username, email=email).first()
        
        if not user:
            # Don't reveal if user exists or not for security
            flash('If your account exists, an admin will review your OTP reset request.', 'info')
            return redirect(url_for('login'))
        
        # Log the OTP reset request
        log = AuditLog(
            user_id=user.id,
            action='requested OTP reset',
            timestamp=datetime.utcnow(),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        flash('Your OTP reset request has been submitted. An admin will review it.', 'info')
        return redirect(url_for('login'))
    
    return render_template('request_otp_reset.html')

@app.route('/share-file/<int:file_id>', methods=['GET', 'POST'])
@login_required
def share_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Check if user has permission to share this file
    # Allow sharing if:
    # 1. User is the file owner
    # 2. User is an admin
    has_permission = (file.user_id == current_user.id or current_user.is_admin)
    
    if not has_permission:
        flash('You do not have permission to share this file', 'danger')
        return redirect(url_for('dashboard'))
    
    # Convert UTC time to local time for display
    if file.upload_date:
        file.upload_date = utc_to_local(file.upload_date)
    
    form = FileShareForm()
    
    # Get all users except current user and those already shared with
    shared_user_ids = [share.user_id for share in file.shares]
    available_users = User.query.filter(
        User.id != current_user.id,
        ~User.id.in_(shared_user_ids) if shared_user_ids else True
    ).all()
    
    form.user_id.choices = [(user.id, user.username) for user in available_users]
    
    if form.validate_on_submit():
        # Check if the file is already shared with this user
        existing_share = FileShare.query.filter_by(
            file_id=file.id, 
            user_id=form.user_id.data
        ).first()
        
        if existing_share:
            flash(f'This file is already shared with this user', 'warning')
        else:
            # Create new share
            share = FileShare(
                file_id=file.id,
                user_id=form.user_id.data,
                shared_by=current_user.id
            )
            db.session.add(share)
            
            # Update file public status if changed
            if file.is_public != form.is_public.data:
                file.is_public = form.is_public.data
            
            # Log the action
            log = AuditLog(
                user_id=current_user.id,
                action=f"Shared file: {file.filename} with user ID: {form.user_id.data}",
                ip_address=request.remote_addr
            )
            db.session.add(log)
            
            db.session.commit()
            flash('File shared successfully', 'success')
            return redirect(url_for('dashboard'))
    else:
        # Pre-fill the form with current values
        form.is_public.data = file.is_public
    
    # Get current shares for display
    current_shares = []
    for share in file.shares:
        user = User.query.get(share.user_id)
        if user:
            current_shares.append({
                'id': share.id,
                'username': user.username,
                'shared_date': utc_to_local(share.shared_date).strftime('%Y-%m-%d %H:%M:%S')
            })
    
    return render_template('share_file.html', form=form, file=file, current_shares=current_shares)

@app.route('/delete-file/<int:file_id>')
@login_required
def delete_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Check if user has permission to delete this file
    # Allow deletion if:
    # 1. User is the file owner
    # 2. User is an admin
    has_permission = (file.user_id == current_user.id or current_user.is_admin)
    
    if not has_permission:
        flash('You do not have permission to delete this file', 'danger')
        return redirect(url_for('dashboard'))
    
    try:
        # Get the file path
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.encrypted_filename)
        
        # Delete the physical file if it exists
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Log the action
        log = AuditLog(
            user_id=current_user.id,
            action=f"Deleted file: {file.filename}",
            ip_address=request.remote_addr
        )
        db.session.add(log)
        
        # Delete the file record from the database
        # This will also delete related file shares due to cascade
        db.session.delete(file)
        db.session.commit()
        
        flash('File deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error deleting file: {str(e)}")
        flash(f'Error deleting file: {str(e)}', 'danger')
    
    # Redirect to the dashboard (works for both admin and regular users)
    return redirect(url_for('dashboard'))

# API Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            # Decode token
            data = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            current_user = User.query.get(data['user_id'])
            
            if not current_user:
                return jsonify({'message': 'User not found'}), 401
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# API Routes
@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing username or password'}), 400
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user or not user.check_password(data.get('password')):
        return jsonify({'message': 'Invalid username or password'}), 401
    
    if not user.is_approved:
        return jsonify({'message': 'Your account is pending approval by an admin'}), 403
    
    # Check if user has OTP set up
    if not user.otp_secret:
        # Generate OTP secret
        user.generate_otp_secret()
        db.session.commit()
        
        # Generate QR code
        totp_uri = pyotp.totp.TOTP(user.otp_secret).provisioning_uri(
            name=user.email,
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
        qr_code = base64.b64encode(buffered.getvalue()).decode()
        
        # Generate temporary token for OTP setup
        token = jwt.encode(
            {'user_id': user.id, 'exp': datetime.utcnow() + timedelta(minutes=10)},
            JWT_SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )
        
        return jsonify({
            'status': 'success',
            'requires_setup_otp': True,
            'otp_secret': user.otp_secret,
            'qr_code': qr_code,
            'token': token
        })
    
    # User has OTP set up, require OTP verification
    return jsonify({'status': 'success', 'requires_otp': True})

@app.route('/api/verify-otp', methods=['POST'])
def api_verify_otp():
    data = request.json
    
    if not data or not data.get('username') or not data.get('otp_code'):
        return jsonify({'message': 'Missing username or OTP code'}), 400
    
    user = User.query.filter_by(username=data.get('username')).first()
    
    if not user:
        return jsonify({'message': 'User not found'}), 401
    
    if not user.otp_secret:
        return jsonify({'message': 'OTP not set up for this user'}), 400
    
    totp = pyotp.TOTP(user.otp_secret)
    
    if totp.verify(data.get('otp_code')):
        # Generate token
        token = jwt.encode(
            {'user_id': user.id, 'exp': datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION)},
            JWT_SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )
        
        # Log the login activity
        log = AuditLog(
            user_id=user.id,
            action='login via API',
            timestamp=datetime.utcnow(),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'token': token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_admin': user.is_admin
            }
        })
    else:
        return jsonify({'message': 'Invalid OTP code'}), 401

@app.route('/api/files', methods=['GET'])
@token_required
def api_get_files(current_user):
    try:
        # Get all files in the system
        files = File.query.all()
        
        # Convert to list of dictionaries
        files_data = []
        for file in files:
            # Convert UTC time to local time
            local_upload_date = utc_to_local(file.upload_date)
            owner = User.query.get(file.user_id)
            
            files_data.append({
                'id': file.id,
                'filename': file.filename,
                'upload_date': local_upload_date.strftime('%Y-%m-%d %H:%M:%S'),
                'file_size': file.file_size,
                'owner': owner.username if owner else 'Unknown',
                'is_public': file.is_public,
                'is_owner': file.user_id == current_user.id
            })
        
        return jsonify({'files': files_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/files/shared', methods=['GET'])
@token_required
def api_get_shared_files(current_user):
    try:
        # Get files shared with the user
        shared_files_query = db.session.query(File).join(
            FileShare, File.id == FileShare.file_id
        ).filter(
            FileShare.user_id == current_user.id
        )
        
        # Get public files
        public_files_query = File.query.filter(
            File.is_public == True,
            File.user_id != current_user.id
        )
        
        # Combine the queries
        shared_files = shared_files_query.union(public_files_query).all()
        
        # Convert to list of dictionaries
        files_data = []
        for file in shared_files:
            # Convert UTC time to local time
            local_upload_date = utc_to_local(file.upload_date)
            
            owner = User.query.get(file.user_id)
            files_data.append({
                'id': file.id,
                'filename': file.filename,
                'upload_date': local_upload_date.strftime('%Y-%m-%d %H:%M:%S'),
                'file_size': file.file_size,
                'owner': owner.username if owner else 'Unknown',
                'is_public': file.is_public
            })
        
        return jsonify({'files': files_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
@token_required
def api_upload_file(current_user):
    if 'file' not in request.files:
        return jsonify({'message': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Create a unique filename
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        
        # Save the file temporarily
        temp_path = os.path.join(os.getcwd(), 'temp', unique_filename)
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        file.save(temp_path)
        
        # Encrypt the file
        encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename + '.enc')
        encrypt_file(temp_path, encrypted_path, current_user.id)
        
        # Get file size
        file_size = os.path.getsize(temp_path)
        
        # Remove the temporary file
        os.remove(temp_path)
        
        # Save file info to database
        new_file = File(
            filename=filename,
            encrypted_filename=unique_filename + '.enc',
            user_id=current_user.id,
            upload_date=datetime.utcnow(),
            file_size=file_size
        )
        db.session.add(new_file)
        
        # Log the upload
        log = AuditLog(
            user_id=current_user.id,
            action=f'upload file via API: {filename}',
            timestamp=datetime.utcnow(),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'status': 'success', 'message': 'File uploaded successfully'})
    else:
        return jsonify({'message': 'Invalid file type'}), 400

@app.route('/api/download/<int:file_id>', methods=['GET'])
@token_required
def api_download_file(current_user, file_id):
    file = File.query.get_or_404(file_id)
    
    # All authenticated users can access files
    # Just check if the user is authenticated (which is handled by @token_required)
    
    encrypted_path = os.path.join(app.config['UPLOAD_FOLDER'], file.encrypted_filename)
    
    # Create a temporary directory for decrypted files if it doesn't exist
    temp_dir = os.path.join(os.getcwd(), 'temp_decrypted')
    os.makedirs(temp_dir, exist_ok=True)
    
    # Decrypt the file to a temporary location
    decrypted_path = os.path.join(temp_dir, file.filename)
    decrypt_file(encrypted_path, decrypted_path, file.user_id)
        
    # Log the file access
    log = AuditLog(
        user_id=current_user.id,
        action=f'download file via API: {file.filename}',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    return send_file(decrypted_path, as_attachment=True, download_name=file.filename)

@app.route('/api/logout', methods=['POST'])
@token_required
def api_logout(current_user):
    # Log the logout activity
    log = AuditLog(
        user_id=current_user.id,
        action='logout via API',
        timestamp=datetime.utcnow(),
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({'status': 'success', 'message': 'Logged out successfully'})

def get_local_ips():
    hostname = socket.gethostname()
    # Get the local IP address
    try:
        # Get local IP using socket connection
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Doesn't need to be reachable
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
        return [local_ip]
    except:
        # Fallback to getting all possible IPs
        try:
            return [ip for ip in socket.gethostbyname_ex(hostname)[2] if not ip.startswith('127.')]
        except:
            return []

@app.route('/network-access')
@login_required
def network_access():
    # Get all local IP addresses
    local_ips = get_local_ips()
    
    # Create URLs for each IP
    urls = [f'http://{ip}:5000' for ip in local_ips]
    
    # Add localhost URL
    urls.append('http://127.0.0.1:5000')
    
    return render_template('network_access.html', urls=urls)

@app.route('/text-crypto', methods=['GET', 'POST'])
@login_required
def text_crypto():
    form = TextCryptoForm()
    result = None
    error = None
    
    if form.validate_on_submit():
        text = form.text.data
        password = form.password.data
        operation = form.operation.data
        
        try:
            if operation == 'encrypt':
                result = encrypt_text(text, password)
                
                # Log the encryption activity
                log = AuditLog(
                    user_id=current_user.id,
                    action='text encryption',
                    timestamp=datetime.utcnow(),
                    ip_address=request.remote_addr
                )
                db.session.add(log)
                db.session.commit()
                
            else:  # decrypt
                decrypted = decrypt_text(text, password)
                if decrypted is not None:
                    result = decrypted
                    
                    # Log the decryption activity
                    log = AuditLog(
                        user_id=current_user.id,
                        action='text decryption',
                        timestamp=datetime.utcnow(),
                        ip_address=request.remote_addr
                    )
                    db.session.add(log)
                    db.session.commit()
                else:
                    error = "Decryption failed. Please check your password and encrypted text."
        except Exception as e:
            error = f"An error occurred: {str(e)}"
    
    return render_template('text_crypto.html', form=form, result=result, error=error)

@app.route('/file-crypto', methods=['GET', 'POST'])
@login_required
def file_crypto():
    form = FileCryptoForm()
    error = None
    success = None
    
    if form.validate_on_submit():
        operation = form.operation.data
        password = form.password.data
        uploaded_file = form.file.data
        
        if uploaded_file:
            filename = secure_filename(uploaded_file.filename)
            
            # Create temp directories if they don't exist
            temp_dir = os.path.join(os.getcwd(), 'temp')
            output_dir = os.path.join(os.getcwd(), 'temp_output')
            os.makedirs(temp_dir, exist_ok=True)
            os.makedirs(output_dir, exist_ok=True)
            
            # Save uploaded file
            temp_path = os.path.join(temp_dir, filename)
            uploaded_file.save(temp_path)
            
            try:
                if operation == 'encrypt':
                    # Set output filename for encryption
                    if not filename.endswith('.encrypted'):
                        output_filename = filename + '.encrypted'
                    else:
                        output_filename = filename
                    
                    output_path = os.path.join(output_dir, output_filename)
                    
                    # Encrypt the file
                    if encrypt_file_with_password(temp_path, output_path, password):
                        # Log the encryption activity
                        log = AuditLog(
                            user_id=current_user.id,
                            action=f'encrypted file: {filename}',
                            timestamp=datetime.utcnow(),
                            ip_address=request.remote_addr
                        )
                        db.session.add(log)
                        db.session.commit()
                        
                        success = 'File encrypted successfully.'
                        
                        # Clean up temp file
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                            
                        # Return the encrypted file to the user
                        @after_this_request
                        def remove_file(response):
                            try:
                                if os.path.exists(output_path):
                                    os.remove(output_path)
                            except Exception as error:
                                app.logger.error("Error removing temp file: %s", error)
                            return response
                            
                        return send_file(output_path, as_attachment=True, download_name=output_filename)
                    else:
                        error = 'Failed to encrypt the file.'
                
                else:  # decrypt
                    # Set output filename for decryption
                    if filename.endswith('.encrypted'):
                        output_filename = filename[:-10]  # Remove .encrypted
                    else:
                        output_filename = 'decrypted_' + filename
                    
                    output_path = os.path.join(output_dir, output_filename)
                    
                    # Decrypt the file
                    if decrypt_file_with_password(temp_path, output_path, password):
                        # Log the decryption activity
                        log = AuditLog(
                            user_id=current_user.id,
                            action=f'decrypted file: {filename}',
                            timestamp=datetime.utcnow(),
                            ip_address=request.remote_addr
                        )
                        db.session.add(log)
                        db.session.commit()
                        
                        success = 'File decrypted successfully.'
                        
                        # Clean up temp file
                        if os.path.exists(temp_path):
                            os.remove(temp_path)
                            
                        # Return the decrypted file to the user and clean up after download
                        @after_this_request
                        def remove_file(response):
                            try:
                                if os.path.exists(output_path):
                                    os.remove(output_path)
                            except Exception as error:
                                app.logger.error("Error removing temp file: %s", error)
                            return response
                            
                        return send_file(output_path, as_attachment=True, download_name=output_filename)
                    else:
                        error = 'Failed to decrypt the file. Please check your password and ensure the file is a valid encrypted file.'
                
            except Exception as e:
                error = f'An error occurred: {str(e)}'
            finally:
                # Clean up temporary files
                if os.path.exists(temp_path):
                    os.remove(temp_path)
    
    # Get user's recent crypto activities for the activity log
    recent_activities = AuditLog.query.filter(
        AuditLog.user_id == current_user.id,
        AuditLog.action.like('%file: %')
    ).order_by(AuditLog.timestamp.desc()).limit(5).all()
    
    # Convert UTC timestamps to local time
    for activity in recent_activities:
        activity.local_time = activity.timestamp.replace(tzinfo=timezone.utc).astimezone()

    return render_template('file_crypto.html', form=form, error=error, success=success, 
                          recent_activities=recent_activities)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Run the app on all network interfaces (0.0.0.0) on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True) 