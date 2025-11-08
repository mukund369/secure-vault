# Secure Vault - Secure File Storage System

Secure Vault is a comprehensive secure file storage system with a web interface. It provides a robust solution for storing sensitive files with multiple layers of security.

## Features

- **Strong Authentication**
  - Password-based authentication
  - Mandatory two-factor authentication (TOTP)
  - Admin approval for new accounts

- **Secure File Management**
  - End-to-end file encryption
  - Secure file upload and download
  - File access control

- **Administrative Controls**
  - User management (approve/delete users)
  - Comprehensive audit logging
  - Security monitoring

## System Architecture

The system consists of:

1. **Flask Web Application**
   - Serves the web interface
   - Provides RESTful API endpoints
   - Handles authentication and file operations

2. **Database**
   - SQLite database for user data, file metadata, and audit logs
   - Encrypted file storage on the server

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/secure-vault.git
   cd secure-vault
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Run the application:
   ```
   python app.py
   ```

4. Access the web interface at `http://127.0.0.1:5000`

## Usage

1. Register a new account (requires admin approval)
2. Log in with your credentials
3. Set up two-factor authentication on first login
4. Upload and download files securely
5. View audit logs (admin only)
6. Manage users (admin only)

## Security Features

- **Password Security**: Passwords are hashed using bcrypt
- **Two-Factor Authentication**: TOTP-based 2FA using standard authenticator apps
- **File Encryption**: AES-256 encryption for all stored files
- **Audit Logging**: Comprehensive logging of all security-relevant actions
- **Session Management**: Secure session handling with timeouts
- **API Security**: JWT-based authentication for API endpoints

## Development

### Project Structure

- `app.py`: Main Flask application
- `models.py`: Database models
- `forms.py`: Web form definitions
- `utils.py`: Utility functions for encryption, etc.
- `templates/`: HTML templates for web interface
- `static/`: Static assets (CSS, JS, images)
- `encrypted_files/`: Storage location for encrypted files

### API Endpoints

- `/api/login`: User authentication
- `/api/verify-otp`: OTP verification
- `/api/files`: List user files
- `/api/upload`: File upload
- `/api/download/<file_id>`: File download
- `/api/logout`: User logout

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Flask for the web framework
- All the open-source libraries that made this project possible 