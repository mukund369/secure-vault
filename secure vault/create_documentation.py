import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

# Create a new Document
doc = Document()

# Set document properties
doc.core_properties.title = "Secure Vault Application Documentation"
doc.core_properties.author = "System Documentation"
doc.core_properties.comments = "Comprehensive documentation of the Secure Vault application"

# Add a title to the document
title = doc.add_heading('Secure Vault Application Documentation', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Add introduction
doc.add_heading('1. Introduction', level=1)
p = doc.add_paragraph('The ')
p.add_run('Secure Vault Application').bold = True
p.add_run(' is a web-based system designed to provide secure file storage and encryption services. This document provides a comprehensive explanation of the codebase, including the technologies used, architecture, and implementation details.')

# Table of contents placeholder
doc.add_heading('Table of Contents', level=1)
doc.add_paragraph('1. Introduction')
doc.add_paragraph('2. System Architecture')
doc.add_paragraph('3. Technologies and Libraries')
doc.add_paragraph('4. Core Modules')
doc.add_paragraph('   4.1. Flask Application (app.py)')
doc.add_paragraph('   4.2. Database Models (models.py)')
doc.add_paragraph('   4.3. Forms (forms.py)')
doc.add_paragraph('   4.4. Utility Functions (utils.py)')
doc.add_paragraph('5. Frontend Implementation')
doc.add_paragraph('   5.1. HTML Templates')
doc.add_paragraph('   5.2. CSS Styling')
doc.add_paragraph('   5.3. JavaScript Functionality')
doc.add_paragraph('6. Security Measures')
doc.add_paragraph('7. Line-by-Line Code Explanations')
doc.add_paragraph('8. Conclusion')

# System Architecture
doc.add_heading('2. System Architecture', level=1)
p = doc.add_paragraph('The Secure Vault application follows a Model-View-Controller (MVC) architecture pattern:')
doc.add_paragraph('• Model: Database models defined in models.py', style='List Bullet')
doc.add_paragraph('• View: HTML templates with Jinja2 templating', style='List Bullet')
doc.add_paragraph('• Controller: Route handlers in app.py', style='List Bullet')

p = doc.add_paragraph('The application is built using the Flask framework, which provides a lightweight and flexible structure. It utilizes SQLAlchemy as an Object-Relational Mapping (ORM) tool for database operations and Flask-Login for user authentication management.')

# Add a simple architecture diagram description
p = doc.add_paragraph('The system architecture consists of several interconnected components:')
doc.add_paragraph('• User Interface Layer: HTML templates, CSS, and JavaScript', style='List Bullet')
doc.add_paragraph('• Application Layer: Flask routes and controllers', style='List Bullet')
doc.add_paragraph('• Service Layer: Utility functions for encryption and file handling', style='List Bullet')
doc.add_paragraph('• Data Access Layer: SQLAlchemy ORM and database models', style='List Bullet')
doc.add_paragraph('• Database Layer: SQLite database (in development) or configured database', style='List Bullet')

# Technologies and Libraries
doc.add_heading('3. Technologies and Libraries', level=1)
doc.add_heading('3.1. Python Libraries', level=2)

libraries_table = doc.add_table(rows=1, cols=3)
libraries_table.style = 'Table Grid'
hdr_cells = libraries_table.rows[0].cells
hdr_cells[0].text = 'Library'
hdr_cells[1].text = 'Purpose'
hdr_cells[2].text = 'Implementation'

# Add library information
libraries = [
    ('Flask', 'Web framework', 'Core application framework, routing, and request handling'),
    ('Flask-Login', 'User authentication', 'Session management and user authentication'),
    ('Flask-WTF', 'Form handling', 'Form creation, validation, and CSRF protection'),
    ('SQLAlchemy', 'ORM database', 'Database models and operations'),
    ('Werkzeug', 'Utilities for WSGI applications', 'Password hashing and file upload handling'),
    ('Cryptography', 'Encryption/decryption', 'AES-256 encryption for files and data'),
    ('PyOTP', 'Two-factor authentication', 'One-time password generation and verification'),
    ('QRcode', 'QR code generation', 'Creating QR codes for 2FA setup'),
    ('JWT', 'JSON Web Tokens', 'API authentication and authorization'),
    ('python-dotenv', 'Environment variables', 'Loading configuration from .env files')
]

for lib, purpose, implementation in libraries:
    row_cells = libraries_table.add_row().cells
    row_cells[0].text = lib
    row_cells[1].text = purpose
    row_cells[2].text = implementation

doc.add_heading('3.2. Frontend Technologies', level=2)
frontend_table = doc.add_table(rows=1, cols=2)
frontend_table.style = 'Table Grid'
hdr_cells = frontend_table.rows[0].cells
hdr_cells[0].text = 'Technology'
hdr_cells[1].text = 'Purpose'

frontend_tech = [
    ('HTML5', 'Structure of web pages'),
    ('CSS3', 'Styling and responsive design'),
    ('JavaScript', 'Client-side interactivity'),
    ('Bootstrap', 'Responsive UI framework'),
    ('Jinja2', 'Template engine for Python'),
    ('Font Awesome', 'Icon library')
]

for tech, purpose in frontend_tech:
    row_cells = frontend_table.add_row().cells
    row_cells[0].text = tech
    row_cells[1].text = purpose

# Core Modules
doc.add_heading('4. Core Modules', level=1)

# App.py
doc.add_heading('4.1. Flask Application (app.py)', level=2)
p = doc.add_paragraph('The app.py file is the main entry point of the application. It initializes the Flask application, configures it, and defines all route handlers.')

doc.add_heading('4.1.1. Application Configuration', level=3)
code = doc.add_paragraph('```python\n'
                       'app = Flask(__name__)\n'
                       'app.config[\'SECRET_KEY\'] = os.getenv(\'SECRET_KEY\', \'default-secret-key\')\n'
                       'app.config[\'SQLALCHEMY_DATABASE_URI\'] = os.getenv(\'DATABASE_URI\', \'sqlite:///secure_vault.db\')\n'
                       'app.config[\'SQLALCHEMY_TRACK_MODIFICATIONS\'] = False\n'
                       'app.config[\'UPLOAD_FOLDER\'] = os.path.join(os.getcwd(), \'encrypted_files\')\n'
                       'app.config[\'MAX_CONTENT_LENGTH\'] = 16 * 1024 * 1024  # 16MB max upload size\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The configuration includes:')
doc.add_paragraph('• SECRET_KEY: Used for session security and cryptographic signing', style='List Bullet')
doc.add_paragraph('• SQLALCHEMY_DATABASE_URI: Database connection string', style='List Bullet')
doc.add_paragraph('• UPLOAD_FOLDER: Directory for storing encrypted files', style='List Bullet')
doc.add_paragraph('• MAX_CONTENT_LENGTH: Maximum allowed file size for uploads', style='List Bullet')

doc.add_heading('4.1.2. Key Routes', level=3)
p = doc.add_paragraph('The application defines several key routes for different functionalities:')

routes_table = doc.add_table(rows=1, cols=3)
routes_table.style = 'Table Grid'
hdr_cells = routes_table.rows[0].cells
hdr_cells[0].text = 'Route'
hdr_cells[1].text = 'Function'
hdr_cells[2].text = 'Description'

routes = [
    ('/', 'index', 'Home page or redirect to dashboard for authenticated users'),
    ('/login', 'login', 'User authentication with username and password'),
    ('/verify-otp', 'verify_otp', 'Two-factor authentication with OTP'),
    ('/register', 'register', 'New user registration'),
    ('/dashboard', 'dashboard', 'Main user interface after login'),
    ('/upload', 'upload_file', 'File upload functionality'),
    ('/download/<int:file_id>', 'download_file', 'Secure file download'),
    ('/file-crypto', 'file_crypto', 'File encryption and decryption functionality'),
    ('/api/*', 'various', 'RESTful API endpoints for programmatic access')
]

for route, func, description in routes:
    row_cells = routes_table.add_row().cells
    row_cells[0].text = route
    row_cells[1].text = func
    row_cells[2].text = description

doc.add_heading('4.1.3. File Encryption Route', level=3)
p = doc.add_paragraph('The file_crypto route is a central feature of the application. It handles both the encryption and decryption of files using AES-256 encryption:')

code = doc.add_paragraph('```python\n'
                       '@app.route(\'/file-crypto\', methods=[\'GET\', \'POST\'])\n'
                       '@login_required\n'
                       'def file_crypto():\n'
                       '    form = FileCryptoForm()\n'
                       '    if form.validate_on_submit():\n'
                       '        operation = form.operation.data\n'
                       '        password = form.password.data\n'
                       '        uploaded_file = form.file.data\n'
                       '        \n'
                       '        # Process file based on operation (encrypt/decrypt)\n'
                       '        # ...\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('Key aspects of this route:')
doc.add_paragraph('• @login_required decorator ensures only authenticated users can access it', style='List Bullet')
doc.add_paragraph('• Form validation to ensure proper inputs', style='List Bullet')
doc.add_paragraph('• File handling with temporary storage locations', style='List Bullet')
doc.add_paragraph('• Password-based encryption and decryption', style='List Bullet')
doc.add_paragraph('• Audit logging for security tracking', style='List Bullet')
doc.add_paragraph('• Secure file cleanup after processing', style='List Bullet')

# Models.py
doc.add_heading('4.2. Database Models (models.py)', level=2)
p = doc.add_paragraph('The models.py file defines the database schema using SQLAlchemy ORM (Object-Relational Mapping). It contains several key models:')

doc.add_heading('4.2.1. User Model', level=3)
code = doc.add_paragraph('```python\n'
                       'class User(db.Model, UserMixin):\n'
                       '    id = db.Column(db.Integer, primary_key=True)\n'
                       '    username = db.Column(db.String(100), unique=True, nullable=False)\n'
                       '    email = db.Column(db.String(100), unique=True, nullable=False)\n'
                       '    password = db.Column(db.String(100), nullable=False)\n'
                       '    otp_secret = db.Column(db.String(32), default=secrets.token_hex(16))\n'
                       '    is_verified = db.Column(db.Boolean, default=False)\n'
                       '    is_admin = db.Column(db.Boolean, default=False)\n'
                       '    # Additional fields...\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The User model:')
doc.add_paragraph('• Inherits from UserMixin to provide Flask-Login integration', style='List Bullet')
doc.add_paragraph('• Stores authentication details (username, email, password)', style='List Bullet')
doc.add_paragraph('• Includes two-factor authentication with otp_secret', style='List Bullet')
doc.add_paragraph('• Maintains user status flags (is_verified, is_admin)', style='List Bullet')
doc.add_paragraph('• References related models through relationships (files, audit_logs)', style='List Bullet')

doc.add_heading('4.2.2. File Model', level=3)
code = doc.add_paragraph('```python\n'
                       'class File(db.Model):\n'
                       '    id = db.Column(db.Integer, primary_key=True)\n'
                       '    filename = db.Column(db.String(100), nullable=False)\n'
                       '    encrypted_filename = db.Column(db.String(100), nullable=False)\n'
                       '    user_id = db.Column(db.Integer, db.ForeignKey(\'user.id\'), nullable=False)\n'
                       '    upload_date = db.Column(db.DateTime, default=datetime.utcnow)\n'
                       '    file_size = db.Column(db.Integer)\n'
                       '    is_public = db.Column(db.Boolean, default=False)\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The File model:')
doc.add_paragraph('• Stores information about uploaded files', style='List Bullet')
doc.add_paragraph('• Links files to users through the user_id foreign key', style='List Bullet')
doc.add_paragraph('• Tracks both original and encrypted filenames', style='List Bullet')
doc.add_paragraph('• Records metadata like upload date and file size', style='List Bullet')
doc.add_paragraph('• Controls access with the is_public flag', style='List Bullet')

doc.add_heading('4.2.3. Other Models', level=3)
p = doc.add_paragraph('The application includes additional models:')
doc.add_paragraph('• AuditLog: Tracks user actions for security monitoring', style='List Bullet')
doc.add_paragraph('• FileShare: Manages file sharing between users', style='List Bullet')

# Forms.py
doc.add_heading('4.3. Forms (forms.py)', level=2)
p = doc.add_paragraph('The forms.py file defines form classes using Flask-WTF, which provides form validation and CSRF protection.')

doc.add_heading('4.3.1. File Crypto Form', level=3)
code = doc.add_paragraph('```python\n'
                       'class FileCryptoForm(FlaskForm):\n'
                       '    operation = RadioField(\'Operation\', \n'
                       '                          choices=[(\'encrypt\', \'Encrypt\'), (\'decrypt\', \'Decrypt\')],\n'
                       '                          default=\'encrypt\',\n'
                       '                          validators=[DataRequired()])\n'
                       '    file = FileField(\'Select File\', \n'
                       '                     validators=[\n'
                       '                         FileRequired()\n'
                       '                     ])\n'
                       '    password = PasswordField(\'Password\', \n'
                       '                            validators=[DataRequired(), Length(min=8)],\n'
                       '                            description="Enter a secure password for encryption/decryption")\n'
                       '    submit = SubmitField(\'Process File\')\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The FileCryptoForm:')
doc.add_paragraph('• Provides options for encryption or decryption operations', style='List Bullet')
doc.add_paragraph('• Includes a file upload field with validation', style='List Bullet')
doc.add_paragraph('• Requires a password with a minimum length of 8 characters', style='List Bullet')
doc.add_paragraph('• Includes a submit button for form processing', style='List Bullet')

doc.add_heading('4.3.2. Other Forms', level=3)
p = doc.add_paragraph('The application includes several other forms:')
doc.add_paragraph('• RegistrationForm: User registration with validation', style='List Bullet')
doc.add_paragraph('• LoginForm: User authentication', style='List Bullet')
doc.add_paragraph('• OTPForm: Two-factor authentication', style='List Bullet')
doc.add_paragraph('• FileUploadForm: File upload with sharing options', style='List Bullet')
doc.add_paragraph('• FileShareForm: Managing file sharing permissions', style='List Bullet')

# Utils.py
doc.add_heading('4.4. Utility Functions (utils.py)', level=2)
p = doc.add_paragraph('The utils.py file contains helper functions for various operations, particularly cryptographic functions.')

doc.add_heading('4.4.1. File Encryption', level=3)
code = doc.add_paragraph('```python\n'
                       'def encrypt_file_with_password(input_path, output_path, password):\n'
                       '    try:\n'
                       '        # Generate a random salt\n'
                       '        salt = os.urandom(16)\n'
                       '        \n'
                       '        # Derive a key from the password\n'
                       '        kdf = PBKDF2HMAC(\n'
                       '            algorithm=hashes.SHA256(),\n'
                       '            length=32,  # 32 bytes = 256 bits\n'
                       '            salt=salt,\n'
                       '            iterations=100000,\n'
                       '            backend=default_backend()\n'
                       '        )\n'
                       '        key = kdf.derive(password.encode())\n'
                       '        \n'
                       '        # Generate a random IV\n'
                       '        iv = os.urandom(16)\n'
                       '        \n'
                       '        # Create an encryptor and encrypt the file\n'
                       '        # ...\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The encryption function:')
doc.add_paragraph('• Generates a random salt to prevent rainbow table attacks', style='List Bullet')
doc.add_paragraph('• Uses PBKDF2 with 100,000 iterations to derive a secure key from the password', style='List Bullet')
doc.add_paragraph('• Generates a random Initialization Vector (IV) for CBC mode', style='List Bullet')
doc.add_paragraph('• Implements AES-256-CBC encryption for strong security', style='List Bullet')
doc.add_paragraph('• Handles padding to ensure proper block alignment', style='List Bullet')
doc.add_paragraph('• Stores the salt and IV with the ciphertext for decryption', style='List Bullet')

doc.add_heading('4.4.2. File Decryption', level=3)
p = doc.add_paragraph('The decryption function reverses the encryption process:')
doc.add_paragraph('• Extracts the salt and IV from the encrypted file', style='List Bullet')
doc.add_paragraph('• Derives the same key using the password and salt', style='List Bullet')
doc.add_paragraph('• Uses AES-256-CBC to decrypt the ciphertext', style='List Bullet')
doc.add_paragraph('• Removes padding to restore the original file', style='List Bullet')

doc.add_heading('4.4.3. Other Utility Functions', level=3)
p = doc.add_paragraph('Additional utility functions include:')
doc.add_paragraph('• allowed_file(): Checks if a file has an allowed extension', style='List Bullet')
doc.add_paragraph('• encrypt_file() and decrypt_file(): System-managed encryption for the vault', style='List Bullet')
doc.add_paragraph('• encrypt_text() and decrypt_text(): Text encryption and decryption', style='List Bullet')

# Frontend Implementation
doc.add_heading('5. Frontend Implementation', level=1)

doc.add_heading('5.1. HTML Templates', level=2)
p = doc.add_paragraph('The application uses Jinja2 templating for HTML generation. The key templates include:')

templates_table = doc.add_table(rows=1, cols=2)
templates_table.style = 'Table Grid'
hdr_cells = templates_table.rows[0].cells
hdr_cells[0].text = 'Template'
hdr_cells[1].text = 'Purpose'

templates = [
    ('base.html', 'Main layout template that others extend'),
    ('login.html', 'User authentication form'),
    ('register.html', 'User registration form'),
    ('dashboard.html', 'Main user interface after login'),
    ('file_crypto.html', 'File encryption and decryption interface'),
    ('upload.html', 'File upload interface'),
    ('admin_dashboard.html', 'Administrator interface')
]

for template, purpose in templates:
    row_cells = templates_table.add_row().cells
    row_cells[0].text = template
    row_cells[1].text = purpose

doc.add_heading('5.1.1. Template Inheritance', level=3)
p = doc.add_paragraph('The application uses template inheritance to maintain consistency across pages:')
code = doc.add_paragraph('```html\n'
                       '{% extends "base.html" %}\n\n'
                       '{% block title %}Secure Vault - File Encryption/Decryption{% endblock %}\n\n'
                       '{% block content %}\n'
                       '    <!-- Page content here -->\n'
                       '{% endblock %}\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('This approach:')
doc.add_paragraph('• Promotes code reuse and consistency', style='List Bullet')
doc.add_paragraph('• Simplifies maintenance by centralizing common elements', style='List Bullet')
doc.add_paragraph('• Allows pages to define only what changes from the base template', style='List Bullet')

doc.add_heading('5.2. CSS Styling', level=2)
p = doc.add_paragraph('The application uses both Bootstrap for responsive layout and custom CSS for specific styling needs.')

doc.add_heading('5.2.1. Bootstrap Framework', level=3)
p = doc.add_paragraph('Bootstrap provides a responsive grid system and pre-styled components:')
doc.add_paragraph('• Responsive layout with the 12-column grid system', style='List Bullet')
doc.add_paragraph('• Pre-styled components like cards, alerts, and buttons', style='List Bullet')
doc.add_paragraph('• Consistent spacing using margin and padding utilities', style='List Bullet')
doc.add_paragraph('• Responsive behavior across device sizes', style='List Bullet')

doc.add_heading('5.2.2. Custom CSS', level=3)
p = doc.add_paragraph('Custom CSS is used for specific styling needs:')
code = doc.add_paragraph('```css\n'
                       '.operation-btn {\n'
                       '    width: 48%;\n'
                       '    padding: 14px 16px;\n'
                       '    font-size: 1.1rem;\n'
                       '    font-weight: 500;\n'
                       '    border-radius: 10px;\n'
                       '    transition: all 0.2s ease;\n'
                       '    margin-bottom: 20px;\n'
                       '}\n'
                       '.operation-btn.active {\n'
                       '    background-color: #007bff;\n'
                       '    color: white;\n'
                       '    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);\n'
                       '}\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('The custom CSS includes:')
doc.add_paragraph('• Styling for operation buttons (encrypt/decrypt)', style='List Bullet')
doc.add_paragraph('• Enhanced file upload area with drag-and-drop visuals', style='List Bullet')
doc.add_paragraph('• Custom animations for better user feedback', style='List Bullet')
doc.add_paragraph('• Responsive adjustments for different screen sizes', style='List Bullet')

doc.add_heading('5.3. JavaScript Functionality', level=2)
p = doc.add_paragraph('JavaScript is used to enhance the user interface and provide client-side functionality.')

doc.add_heading('5.3.1. File Upload Enhancement', level=3)
code = doc.add_paragraph('```javascript\n'
                       'dropzone.addEventListener(\'click\', function() {\n'
                       '    fileInput.click();\n'
                       '});\n\n'
                       'fileInput.addEventListener(\'change\', function() {\n'
                       '    if (this.files.length > 0) {\n'
                       '        fileName.textContent = this.files[0].name;\n'
                       '        fileDisplay.style.display = \'block\';\n'
                       '    } else {\n'
                       '        fileName.textContent = \'No file selected\';\n'
                       '        fileDisplay.style.display = \'none\';\n'
                       '    }\n'
                       '});\n'
                       '```')
code.style = 'Intense Quote'

p = doc.add_paragraph('JavaScript is used to:')
doc.add_paragraph('• Enable drag-and-drop file uploads', style='List Bullet')
doc.add_paragraph('• Provide visual feedback during file selection', style='List Bullet')
doc.add_paragraph('• Toggle password visibility for better user experience', style='List Bullet')
doc.add_paragraph('• Update the UI based on selected encryption/decryption operation', style='List Bullet')
doc.add_paragraph('• Display loading indicators during processing', style='List Bullet')

doc.add_heading('5.3.2. Operation Selection', level=3)
code = doc.add_paragraph('```javascript\n'
                       'function setOperation(operation) {\n'
                       '    if (operation === \'encrypt\') {\n'
                       '        encryptBtn.classList.add(\'active\');\n'
                       '        decryptBtn.classList.remove(\'active\');\n'
                       '        submitButton.value = \'Encrypt File\';\n'
                       '        submitButton.innerHTML = \'<i class="fas fa-lock me-2"></i>Encrypt File\';\n'
                       '    } else {\n'
                       '        decryptBtn.classList.add(\'active\');\n'
                       '        encryptBtn.classList.remove(\'active\');\n'
                       '        submitButton.value = \'Decrypt File\';\n'
                       '        submitButton.innerHTML = \'<i class="fas fa-unlock me-2"></i>Decrypt File\';\n'
                       '    }\n'
                       '    \n'
                       '    // Set the appropriate radio button\n'
                       '    operationRadios.forEach(radio => {\n'
                       '        radio.checked = (radio.value === operation);\n'
                       '    });\n'
                       '}\n'
                       '```')
code.style = 'Intense Quote'

# Security Measures
doc.add_heading('6. Security Measures', level=1)
p = doc.add_paragraph('Security is a primary concern for the Secure Vault application. Multiple layers of security are implemented:')

doc.add_heading('6.1. Authentication Security', level=2)
p = doc.add_paragraph('The application implements robust authentication mechanisms:')
doc.add_paragraph('• Secure password hashing using Werkzeug\'s generate_password_hash', style='List Bullet')
doc.add_paragraph('• Two-factor authentication (2FA) using PyOTP', style='List Bullet')
doc.add_paragraph('• Session management with Flask-Login', style='List Bullet')
doc.add_paragraph('• CSRF protection on all forms using Flask-WTF', style='List Bullet')

doc.add_heading('6.2. Cryptographic Security', level=2)
p = doc.add_paragraph('Strong cryptographic methods are used for data protection:')
doc.add_paragraph('• AES-256 in CBC mode for file encryption', style='List Bullet')
doc.add_paragraph('• Secure key derivation with PBKDF2 using 100,000 iterations', style='List Bullet')
doc.add_paragraph('• Unique salt for each encryption operation', style='List Bullet')
doc.add_paragraph('• Secure random IV generation for CBC mode', style='List Bullet')

doc.add_heading('6.3. File Security', level=2)
p = doc.add_paragraph('Secure file handling is implemented throughout the application:')
doc.add_paragraph('• Files are stored in encrypted form on the server', style='List Bullet')
doc.add_paragraph('• Temporary files are securely deleted after processing', style='List Bullet')
doc.add_paragraph('• File validation to prevent malicious uploads', style='List Bullet')
doc.add_paragraph('• Access control based on user permissions', style='List Bullet')

doc.add_heading('6.4. Audit Logging', level=2)
p = doc.add_paragraph('Comprehensive audit logging tracks all security-relevant actions:')
doc.add_paragraph('• User login and logout events', style='List Bullet')
doc.add_paragraph('• File upload, download, encryption, and decryption operations', style='List Bullet')
doc.add_paragraph('• File sharing activities', style='List Bullet')
doc.add_paragraph('• Admin actions', style='List Bullet')
doc.add_paragraph('• IP address tracking for all actions', style='List Bullet')

# Line-by-Line Code Explanations
doc.add_heading('7. Line-by-Line Code Explanations', level=1)
doc.add_paragraph('This section provides a detailed line-by-line explanation of the most important code components in the Secure Vault application.')

# App.py line-by-line
doc.add_heading('7.1. App.py Line-by-Line', level=2)
p = doc.add_paragraph('Below is a detailed explanation of the file_crypto route implementation:')

code_exp = [
    ('@app.route(\'/file-crypto\', methods=[\'GET\', \'POST\'])', 'Defines a route at the URL path /file-crypto that accepts both GET requests (for displaying the form) and POST requests (for processing form submissions).'),
    ('@login_required', 'Flask-Login decorator that ensures only authenticated users can access this route. Unauthenticated users will be redirected to the login page.'),
    ('def file_crypto():', 'Function definition for the route handler.'),
    ('form = FileCryptoForm()', 'Creates an instance of the FileCryptoForm class defined in forms.py. This initializes the form for user input.'),
    ('if form.validate_on_submit():', 'Checks if the form was submitted and all validators passed. This is only true for POST requests with valid data.'),
    ('operation = form.operation.data', 'Retrieves the selected operation (encrypt or decrypt) from the form data.'),
    ('password = form.password.data', 'Retrieves the password entered by the user from the form data.'),
    ('uploaded_file = form.file.data', 'Retrieves the uploaded file object from the form data.'),
    ('filename = secure_filename(uploaded_file.filename)', 'Sanitizes the filename using Werkzeug\'s secure_filename to prevent directory traversal attacks.'),
    ('temp_dir = os.path.join(os.getcwd(), \'temp\')', 'Creates a path for a temporary directory to store the uploaded file.'),
    ('output_dir = os.path.join(os.getcwd(), \'temp_output\')', 'Creates a path for a temporary directory to store the processed (encrypted/decrypted) file.'),
    ('os.makedirs(temp_dir, exist_ok=True)', 'Creates the temporary directory if it doesn\'t exist. The exist_ok parameter prevents errors if the directory already exists.'),
    ('os.makedirs(output_dir, exist_ok=True)', 'Creates the output directory if it doesn\'t exist.'),
    ('temp_path = os.path.join(temp_dir, filename)', 'Constructs the full path for the temporary file.'),
    ('uploaded_file.save(temp_path)', 'Saves the uploaded file to the temporary location.'),
    ('if operation == \'encrypt\':', 'Checks if the user selected the encrypt operation.'),
    ('output_filename = filename + \'.encrypted\'', 'Appends .encrypted to the filename to indicate it\'s an encrypted file.'),
    ('output_path = os.path.join(output_dir, output_filename)', 'Constructs the full path for the output encrypted file.'),
    ('if encrypt_file_with_password(temp_path, output_path, password):', 'Calls the encryption function and checks if it was successful.'),
    ('log = AuditLog(...)', 'Creates an AuditLog entry to record the encryption activity.'),
    ('db.session.add(log)', 'Adds the log entry to the database session.'),
    ('db.session.commit()', 'Commits the database transaction to save the log entry.'),
    ('@after_this_request', 'Registers a function to run after the current request is complete.'),
    ('def remove_file(response):', 'Defines a function to clean up temporary files after the response is sent.'),
    ('return send_file(output_path, as_attachment=True, download_name=output_filename)', 'Sends the encrypted file to the user for download.'),
    ('if os.path.exists(temp_path): os.remove(temp_path)', 'Cleans up the temporary input file if it exists.'),
    ('recent_activities = AuditLog.query.filter(...)', 'Queries the database for recent file encryption/decryption activities by the current user.'),
    ('activity.local_time = activity.timestamp.replace(tzinfo=timezone.utc).astimezone()', 'Converts UTC timestamps to local time for better user experience.'),
    ('return render_template(\'file_crypto.html\', form=form, error=error, success=success, recent_activities=recent_activities)', 'Renders the template with all necessary data.')
]

code_explanation_table = doc.add_table(rows=1, cols=2)
code_explanation_table.style = 'Table Grid'
hdr_cells = code_explanation_table.rows[0].cells
hdr_cells[0].text = 'Code Line'
hdr_cells[1].text = 'Explanation'

for code, explanation in code_exp:
    row_cells = code_explanation_table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = explanation

# Utils.py line-by-line
doc.add_heading('7.2. Utils.py Line-by-Line', level=2)
p = doc.add_paragraph('Below is a detailed explanation of the encryption and decryption functions:')

utils_code_exp = [
    ('def encrypt_file_with_password(input_path, output_path, password):', 'Function definition for encrypting a file with a password. Takes the input file path, output file path, and password as parameters.'),
    ('salt = os.urandom(16)', 'Generates a cryptographically secure random 16-byte salt. The salt ensures that identical files encrypted with the same password will have different ciphertexts.'),
    ('kdf = PBKDF2HMAC(...)', 'Creates a key derivation function object that uses PBKDF2 with HMAC-SHA256.'),
    ('algorithm=hashes.SHA256()', 'Specifies SHA-256 as the hash algorithm for the key derivation function.'),
    ('length=32', 'Specifies that the derived key should be 32 bytes (256 bits) long, suitable for AES-256.'),
    ('salt=salt', 'Uses the previously generated random salt in the key derivation.'),
    ('iterations=100000', 'Specifies 100,000 iterations for the key derivation, making brute-force attacks computationally expensive.'),
    ('key = kdf.derive(password.encode())', 'Derives a 256-bit key from the password and salt. The password is encoded to bytes first.'),
    ('iv = os.urandom(16)', 'Generates a cryptographically secure random 16-byte initialization vector (IV) for CBC mode.'),
    ('cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())', 'Creates an AES cipher object with the derived key, CBC mode, and the generated IV.'),
    ('encryptor = cipher.encryptor()', 'Creates an encryptor object from the cipher.'),
    ('with open(input_path, \'rb\') as f: plaintext = f.read()', 'Opens the input file in binary mode and reads its entire contents into memory.'),
    ('padding_length = 16 - (len(plaintext) % 16)', 'Calculates how many bytes of padding are needed to make the plaintext a multiple of 16 bytes (AES block size).'),
    ('padding = bytes([padding_length]) * padding_length', 'Creates a padding string consisting of the padding length value repeated padding_length times.'),
    ('padded_plaintext = plaintext + padding', 'Appends the padding to the plaintext.'),
    ('ciphertext = encryptor.update(padded_plaintext) + encryptor.finalize()', 'Encrypts the padded plaintext and finalizes the encryption process.'),
    ('with open(output_path, \'wb\') as f: f.write(salt + iv + ciphertext)', 'Writes the salt, IV, and ciphertext to the output file in binary mode.')
]

utils_explanation_table = doc.add_table(rows=1, cols=2)
utils_explanation_table.style = 'Table Grid'
hdr_cells = utils_explanation_table.rows[0].cells
hdr_cells[0].text = 'Code Line'
hdr_cells[1].text = 'Explanation'

for code, explanation in utils_code_exp:
    row_cells = utils_explanation_table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = explanation

# JavaScript line-by-line
doc.add_heading('7.3. JavaScript Line-by-Line', level=2)
p = doc.add_paragraph('Below is a detailed explanation of the key JavaScript functionality in the file_crypto.html template:')

js_code_exp = [
    ('document.addEventListener(\'DOMContentLoaded\', function() {...})', 'Adds an event listener that runs the enclosed function when the DOM content is fully loaded.'),
    ('const fileInput = document.getElementById(\'file-input\')', 'Gets a reference to the file input element using its ID.'),
    ('const dropzone = document.getElementById(\'dropzone\')', 'Gets a reference to the dropzone element where users can drag and drop files.'),
    ('dropzone.addEventListener(\'click\', function() { fileInput.click(); })', 'Makes the dropzone clickable by triggering a click on the hidden file input when the dropzone is clicked.'),
    ('fileInput.addEventListener(\'change\', function() {...})', 'Adds an event listener that runs when the user selects a file using the file input.'),
    ('if (this.files.length > 0) { ... } else { ... }', 'Checks if any files were selected and updates the UI accordingly.'),
    ('fileName.textContent = this.files[0].name', 'Updates the displayed filename with the name of the selected file.'),
    ('fileDisplay.style.display = \'block\'', 'Makes the file display element visible.'),
    ('dropzone.addEventListener(\'drop\', handleDrop, false)', 'Adds an event listener for when files are dropped onto the dropzone.'),
    ('function handleDrop(e) { ... }', 'Defines the function that handles the drop event.'),
    ('const dt = e.dataTransfer', 'Gets the DataTransfer object from the drop event.'),
    ('const files = dt.files', 'Gets the files from the DataTransfer object.'),
    ('fileInput.files = files', 'Sets the files property of the file input to the dropped files.'),
    ('togglePassword.addEventListener(\'click\', function() {...})', 'Adds a click event listener to the password visibility toggle button.'),
    ('const type = passwordInput.getAttribute(\'type\') === \'password\' ? \'text\' : \'password\'', 'Toggles between password and text types.'),
    ('passwordInput.setAttribute(\'type\', type)', 'Updates the input type to show or hide the password.'),
    ('this.classList.toggle(\'fa-eye\')', 'Toggles the eye icon class.'),
    ('this.classList.toggle(\'fa-eye-slash\')', 'Toggles the eye-slash icon class.'),
    ('function setOperation(operation) {...}', 'Defines a function to update the UI based on the selected operation (encrypt/decrypt).'),
    ('submitButton.classList.add(\'processing\')', 'Adds a processing class to the submit button to show a loading state.'),
    ('submitButton.disabled = true', 'Disables the submit button to prevent multiple submissions.'),
    ('submitButton.innerHTML = `<i class="fas fa-spinner spinner"></i> Processing...`', 'Updates the button text to show a loading spinner and "Processing..." text.')
]

js_explanation_table = doc.add_table(rows=1, cols=2)
js_explanation_table.style = 'Table Grid'
hdr_cells = js_explanation_table.rows[0].cells
hdr_cells[0].text = 'Code Line'
hdr_cells[1].text = 'Explanation'

for code, explanation in js_code_exp:
    row_cells = js_explanation_table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = explanation

# CSS line-by-line
doc.add_heading('7.4. CSS Line-by-Line', level=2)
p = doc.add_paragraph('Below is a detailed explanation of the key CSS styles in the file_crypto.html template:')

css_code_exp = [
    ('.operation-btn { width: 48%; }', 'Sets the width of operation buttons to 48% to allow two buttons to fit side by side with some spacing.'),
    ('.operation-btn { padding: 14px 16px; }', 'Adds padding inside the buttons for better visual appearance and touch target size.'),
    ('.operation-btn { font-size: 1.1rem; }', 'Sets the font size to 1.1rem for better readability.'),
    ('.operation-btn { font-weight: 500; }', 'Sets the font weight to 500 (medium) for better readability.'),
    ('.operation-btn { border-radius: 10px; }', 'Adds rounded corners to the buttons with a 10px radius.'),
    ('.operation-btn { transition: all 0.2s ease; }', 'Adds a smooth 0.2-second transition for all property changes, making animations smoother.'),
    ('.operation-btn.active { background-color: #007bff; }', 'Sets the background color of active buttons to blue.'),
    ('.operation-btn.active { color: white; }', 'Sets the text color of active buttons to white for better contrast.'),
    ('.operation-btn.active { box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2); }', 'Adds a subtle shadow to active buttons for depth.'),
    ('.file-upload-area { border: 2px dashed #ccc; }', 'Creates a dashed border around the file upload area to indicate it\'s a drop zone.'),
    ('.file-upload-area:hover, .file-upload-area.dragover { border-color: #007bff; }', 'Changes the border color to blue when hovered or when a file is being dragged over.'),
    ('.btn-process { padding: 14px 30px; }', 'Adds substantial padding to the process button for better visibility and touch target size.'),
    ('.btn-process:hover { transform: translateY(-2px); }', 'Slightly lifts the button when hovered for a modern interactive effect.'),
    ('.btn-process.processing .spinner { display: inline-block; }', 'Shows the spinner only when the button is in the processing state.'),
    ('@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }', 'Defines a rotation animation from 0 to 360 degrees for the spinner.')
]

css_explanation_table = doc.add_table(rows=1, cols=2)
css_explanation_table.style = 'Table Grid'
hdr_cells = css_explanation_table.rows[0].cells
hdr_cells[0].text = 'CSS Rule'
hdr_cells[1].text = 'Explanation'

for code, explanation in css_code_exp:
    row_cells = css_explanation_table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = explanation

# HTML line-by-line
doc.add_heading('7.5. HTML Template Line-by-Line', level=2)
p = doc.add_paragraph('Below is a detailed explanation of the key HTML elements in the file_crypto.html template:')

html_code_exp = [
    ('{% extends "base.html" %}', 'Extends the base template, inheriting its structure and layout.'),
    ('{% block title %}Secure Vault - File Encryption/Decryption{% endblock %}', 'Defines the page title that appears in the browser tab.'),
    ('{% block content %} ... {% endblock %}', 'Defines the content block that will be inserted into the base template.'),
    ('<div class="file-crypto-container">', 'Container element that holds the entire file encryption/decryption interface.'),
    ('<div class="card">', 'Creates a card component with a header, body, and potentially a footer.'),
    ('<div class="alert alert-info">', 'Creates an informational alert box with a blue background.'),
    ('{{ form.hidden_tag() }}', 'Renders hidden fields, especially the CSRF token for security.'),
    ('<div class="operation-toggle">', 'Container for the operation selection buttons.'),
    ('{{ form.operation(class="operation-hidden") }}', 'Renders the hidden radio buttons for selecting the operation.'),
    ('<button type="button" id="encrypt-btn" class="btn operation-btn active">', 'Creates a button for selecting the encrypt operation, initially active.'),
    ('<div class="file-upload-area" id="dropzone">', 'Creates a designated area for file uploads with drag-and-drop support.'),
    ('{{ form.file(class="custom-file-input", id="file-input") }}', 'Renders the hidden file input element.'),
    ('<div class="password-input">', 'Container for the password input and visibility toggle.'),
    ('<i class="fas fa-eye toggle-password" id="toggle-password"></i>', 'Icon button to toggle password visibility.'),
    ('{{ form.submit(class="btn btn-primary btn-process", id="submit-btn") }}', 'Renders the submit button for processing the file.'),
    ('{% if recent_activities %} ... {% endif %}', 'Conditionally renders the recent activities section if there are activities to show.'),
    ('<table class="table table-hover mb-0">', 'Creates a table with hover effects for displaying recent activities.')
]

html_explanation_table = doc.add_table(rows=1, cols=2)
html_explanation_table.style = 'Table Grid'
hdr_cells = html_explanation_table.rows[0].cells
hdr_cells[0].text = 'HTML Element'
hdr_cells[1].text = 'Explanation'

for code, explanation in html_code_exp:
    row_cells = html_explanation_table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = explanation

# Rename original conclusion to be section 8
doc.add_heading('8. Conclusion', level=1)
p = doc.add_paragraph('The Secure Vault application is a robust, security-focused file storage and encryption system. It combines:')
doc.add_paragraph('• Modern web development practices with Flask and SQLAlchemy', style='List Bullet')
doc.add_paragraph('• Strong security measures including AES-256 encryption', style='List Bullet')
doc.add_paragraph('• User-friendly interface with responsive design', style='List Bullet')
doc.add_paragraph('• Comprehensive audit logging for security monitoring', style='List Bullet')

p = doc.add_paragraph('The application demonstrates how to build a secure system while maintaining usability and performance. It can be extended with additional features such as enhanced sharing options, more granular access controls, or integration with external storage services.')

# Save the document
doc.save('Secure_Vault_Documentation.docx')

print("Documentation has been created successfully as 'Secure_Vault_Documentation.docx'") 