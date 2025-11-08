"""
File Explanations for Secure Vault Application
This script provides detailed explanations of each file in the project
"""

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*80)
    print(f" {text} ".center(80, "="))
    print("="*80)

def print_section(title):
    """Print a section title"""
    print("\n" + "-"*80)
    print(f" {title} ".center(80, "-"))
    print("-"*80)

def print_file_explanation(filename, description, key_components, line_by_line=None):
    """Print a detailed explanation of a file"""
    print_header(f"FILE: {filename}")
    print(description + "\n")
    
    print_section("Key Components")
    for component, explanation in key_components:
        print(f"• {component}:")
        print(f"  {explanation}")
        print()
    
    if line_by_line:
        print_section("Line-by-Line Explanations")
        for line, explanation in line_by_line:
            print(f"• {line}:")
            print(f"  {explanation}")
            print()

# APP.PY
print_file_explanation(
    "app.py",
    """The main Flask application file that serves as the entry point for the Secure Vault application.
It initializes the Flask app, configures it, sets up routes, and defines the core functionality.""",
    [
        ("Imports", "Imports necessary libraries including Flask, SQLAlchemy, cryptography modules, and custom modules"),
        ("Configuration", "Sets up Flask configuration including secret key, database URI, upload folder, and file size limits"),
        ("Route Handlers", "Defines routes for user authentication, file operations, and API endpoints"),
        ("File Operations", "Includes functions for file upload, download, encryption, and decryption"),
        ("Authentication", "Implements login, registration, and two-factor authentication"),
        ("Error Handling", "Provides error handling for various scenarios"),
    ],
    [
        ("app = Flask(__name__)", "Creates a new Flask application instance"),
        ("app.config['SECRET_KEY']", "Sets a secret key for session security and CSRF protection"),
        ("@app.route('/file-crypto')", "Defines the route for file encryption/decryption"),
        ("@login_required", "Ensures only authenticated users can access protected routes"),
        ("form.validate_on_submit()", "Validates form data on submission"),
        ("encrypt_file_with_password()", "Calls the encryption utility function"),
        ("AuditLog()", "Creates an audit log entry for security tracking"),
        ("send_file()", "Sends the processed file to the user"),
    ]
)

# MODELS.PY
print_file_explanation(
    "models.py",
    """Defines the database models using SQLAlchemy ORM (Object-Relational Mapping).
This file contains the data structure for users, files, audit logs, and file sharing.""",
    [
        ("User Model", "Represents users in the system with authentication and profile information"),
        ("File Model", "Represents files uploaded to the system, including metadata and ownership"),
        ("AuditLog Model", "Tracks user actions for security and compliance"),
        ("FileShare Model", "Manages file sharing between users with permissions"),
    ],
    [
        ("db = SQLAlchemy()", "Creates a SQLAlchemy instance for database operations"),
        ("class User(db.Model, UserMixin)", "Defines the User model with Flask-Login integration"),
        ("id = db.Column(db.Integer, primary_key=True)", "Defines the primary key column"),
        ("username = db.Column(db.String(100), unique=True)", "Defines a unique username column"),
        ("password = db.Column(db.String(100), nullable=False)", "Stores the hashed password"),
        ("otp_secret = db.Column(db.String(32))", "Stores the secret key for two-factor authentication"),
        ("files = db.relationship('File', backref='owner')", "Establishes a one-to-many relationship with File model"),
    ]
)

# FORMS.PY
print_file_explanation(
    "forms.py",
    """Defines form classes using Flask-WTF for user input handling and validation.
These forms are used for user registration, login, file upload, and file operations.""",
    [
        ("RegistrationForm", "Handles user registration with validation"),
        ("LoginForm", "Manages user authentication"),
        ("OTPForm", "Handles two-factor authentication"),
        ("FileUploadForm", "Manages file uploads with optional sharing"),
        ("FileCryptoForm", "Handles file encryption and decryption"),
    ],
    [
        ("class FileCryptoForm(FlaskForm)", "Creates a form for file encryption/decryption"),
        ("operation = RadioField()", "Creates a radio button field for selecting operation type"),
        ("file = FileField()", "Creates a file upload field"),
        ("password = PasswordField()", "Creates a password field with validation"),
        ("validators=[DataRequired(), Length(min=8)]", "Adds validation rules to ensure data quality"),
        ("submit = SubmitField('Process File')", "Creates a submit button"),
    ]
)

# UTILS.PY
print_file_explanation(
    "utils.py",
    """Contains utility functions for various operations, particularly cryptographic functions.
This file provides the core encryption and decryption functionality for the application.""",
    [
        ("File Encryption", "Functions for encrypting files using AES-256"),
        ("File Decryption", "Functions for decrypting files using AES-256"),
        ("File Validation", "Functions to validate file types and sizes"),
        ("Helper Functions", "Miscellaneous helper functions"),
    ],
    [
        ("def encrypt_file_with_password()", "Encrypts a file using a user-provided password"),
        ("salt = os.urandom(16)", "Generates a cryptographically secure random salt"),
        ("kdf = PBKDF2HMAC()", "Creates a key derivation function with 100,000 iterations"),
        ("key = kdf.derive(password.encode())", "Derives a 256-bit key from the password"),
        ("iv = os.urandom(16)", "Generates a random initialization vector for CBC mode"),
        ("cipher = Cipher(algorithms.AES(key), modes.CBC(iv))", "Creates an AES-256-CBC cipher"),
        ("ciphertext = encryptor.update(padded_plaintext)", "Encrypts the padded plaintext"),
        ("f.write(salt + iv + ciphertext)", "Writes the salt, IV, and ciphertext to the output file"),
    ]
)

# TEMPLATES/BASE.HTML
print_file_explanation(
    "templates/base.html",
    """The base HTML template that defines the overall structure and layout of the application.
All other templates extend this base template for consistency.""",
    [
        ("HTML Structure", "Basic HTML5 structure with head and body sections"),
        ("Navigation", "Responsive navigation bar with links to different sections"),
        ("Content Block", "Placeholder for content from child templates"),
        ("CSS/JS Integration", "Links to Bootstrap, custom CSS, and JavaScript files"),
        ("Footer", "Common footer content"),
    ],
    [
        ("<!DOCTYPE html>", "Declares the document as HTML5"),
        ("{% block title %}{% endblock %}", "Defines a block for page title that child templates can override"),
        ('<link rel="stylesheet" href="{{ url_for(\'static\', filename=\'css/bootstrap.min.css\') }}">', "Links to Bootstrap CSS"),
        ("{% block content %}{% endblock %}", "Defines the main content block for child templates"),
        ("{% if current_user.is_authenticated %}", "Conditionally displays content for authenticated users"),
        ("{% block extra_js %}{% endblock %}", "Allows child templates to add custom JavaScript"),
    ]
)

# TEMPLATES/FILE_CRYPTO.HTML
print_file_explanation(
    "templates/file_crypto.html",
    """The template for the file encryption and decryption page.
It provides a user interface for selecting operation type, uploading files, and entering passwords.""",
    [
        ("Template Inheritance", "Extends the base template"),
        ("Custom CSS", "Defines styles specific to this page"),
        ("Form", "Renders the FileCryptoForm with operation selection, file upload, and password input"),
        ("Operation Selection", "Buttons for selecting encrypt or decrypt operations"),
        ("File Upload Area", "Drag-and-drop area for file selection"),
        ("Recent Activities", "Displays recent encryption/decryption activities"),
        ("JavaScript", "Enhances the UI with drag-and-drop, password toggle, and operation selection"),
    ],
    [
        ("{% extends 'base.html' %}", "Inherits the structure and styling from the base template"),
        ("{% block extra_css %}", "Adds custom CSS styles for this page"),
        ("{{ form.hidden_tag() }}", "Includes CSRF protection token"),
        ('<button type="button" id="encrypt-btn" class="btn operation-btn active">', "Button for selecting encrypt operation"),
        ('<div class="file-upload-area" id="dropzone">', "Defines the drag-and-drop area for file uploads"),
        ("{{ form.password(class='form-control') }}", "Renders the password input field"),
        ("{% if recent_activities %}", "Conditionally displays recent activities if available"),
        ("document.addEventListener('DOMContentLoaded', function() {...}", "Sets up JavaScript functionality when the DOM is loaded"),
    ]
)

# OVERALL ARCHITECTURE
print_header("OVERALL ARCHITECTURE")
print("""The Secure Vault application follows a Model-View-Controller (MVC) architecture pattern:

1. Models (models.py):
   - Define the data structure and relationships
   - Handle database interactions
   - Implement business logic related to data

2. Views (templates/*.html):
   - Present the data to the user
   - Define the user interface
   - Use Jinja2 templating for dynamic content

3. Controllers (app.py):
   - Process user input
   - Interact with models to fetch or update data
   - Select the appropriate view to render

4. Utilities (utils.py):
   - Provide helper functions
   - Implement cryptographic operations
   - Handle file operations

The application is built with Flask, which provides a lightweight framework for web development.
SQLAlchemy is used as an ORM for database operations, and Flask-Login manages user authentication.
The frontend uses Bootstrap for responsive design, with custom CSS and JavaScript for enhanced functionality.

Security is a primary concern, with features including:
- Strong encryption (AES-256)
- Secure password handling
- Two-factor authentication
- Comprehensive audit logging
- CSRF protection

The file encryption and decryption functionality allows users to:
1. Select an operation (encrypt or decrypt)
2. Upload a file
3. Enter a password
4. Process the file
5. Download the result

All operations are logged for security and auditing purposes.""")

print("\nThis explanation provides a comprehensive overview of each file in the Secure Vault application.")

if __name__ == "__main__":
    print("\nRun this script to see detailed explanations of each file in the project.") 