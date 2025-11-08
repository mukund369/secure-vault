import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import base64

# List of allowed file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png', 'zip'}

def allowed_file(filename):
    """Check if the file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def derive_key(user_id, salt=None):
    """Derive an encryption key from the user ID and a salt"""
    if salt is None:
        salt = os.urandom(16)
    
    # Convert user_id to bytes if it's an integer
    if isinstance(user_id, int):
        user_id = str(user_id).encode()
    elif isinstance(user_id, str):
        user_id = user_id.encode()
    
    # Use PBKDF2 to derive a key
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,  # 32 bytes = 256 bits for AES-256
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    
    key = kdf.derive(user_id)
    return key, salt

def encrypt_file(input_file_path, output_file_path, user_id):
    """Encrypt a file using AES-256-CBC"""
    # Generate a random IV
    iv = os.urandom(16)
    
    # Derive key from user_id
    key, salt = derive_key(user_id)
    
    # Create an encryptor object
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # Read the input file
    with open(input_file_path, 'rb') as f:
        plaintext = f.read()
    
    # Pad the plaintext to be a multiple of 16 bytes (AES block size)
    padder = algorithms.AES.block_size - (len(plaintext) % algorithms.AES.block_size)
    plaintext += bytes([padder]) * padder
    
    # Encrypt the data
    ciphertext = encryptor.update(plaintext) + encryptor.finalize()
    
    # Write the salt, IV, and ciphertext to the output file
    with open(output_file_path, 'wb') as f:
        f.write(salt)
        f.write(iv)
        f.write(ciphertext)

def decrypt_file(input_file_path, output_file_path, user_id):
    """Decrypt a file using AES-256-CBC"""
    # Read the encrypted file
    with open(input_file_path, 'rb') as f:
        # Read the salt (first 16 bytes)
        salt = f.read(16)
        # Read the IV (next 16 bytes)
        iv = f.read(16)
        # Read the rest as ciphertext
        ciphertext = f.read()
    
    # Derive key from user_id and salt
    key, _ = derive_key(user_id, salt)
    
    # Create a decryptor object
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    
    # Decrypt the data
    plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    
    # Remove padding
    padder = plaintext[-1]
    plaintext = plaintext[:-padder]
    
    # Write the decrypted data to the output file
    with open(output_file_path, 'wb') as f:
        f.write(plaintext)

def generate_encryption_key():
    """Generate a random encryption key"""
    return base64.urlsafe_b64encode(os.urandom(32)).decode('utf-8')

def encrypt_text(text, password):
    """Encrypt a text string using AES-256-CBC with a password"""
    # Generate a random salt and IV
    salt = os.urandom(16)
    iv = os.urandom(16)
    
    # Derive key from password
    key, _ = derive_key(password, salt)
    
    # Convert text to bytes
    plaintext = text.encode('utf-8')
    
    # Pad the plaintext
    padder = algorithms.AES.block_size - (len(plaintext) % algorithms.AES.block_size)
    plaintext += bytes([padder]) * padder
    
    # Create an encryptor object
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # Encrypt the data
    ciphertext = encryptor.update(plaintext) + encryptor.finalize()
    
    # Combine salt, IV, and ciphertext
    encrypted_data = salt + iv + ciphertext
    
    # Convert to base64 for easy storage and transmission
    return base64.b64encode(encrypted_data).decode('utf-8')

def decrypt_text(encrypted_text, password):
    """Decrypt a text string using AES-256-CBC with a password"""
    try:
        # Convert from base64
        encrypted_data = base64.b64decode(encrypted_text)
        
        # Extract salt, IV, and ciphertext
        salt = encrypted_data[:16]
        iv = encrypted_data[16:32]
        ciphertext = encrypted_data[32:]
        
        # Derive key from password and salt
        key, _ = derive_key(password, salt)
        
        # Create a decryptor object
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        
        # Decrypt the data
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding
        padder = plaintext[-1]
        plaintext = plaintext[:-padder]
        
        # Convert bytes back to string
        return plaintext.decode('utf-8')
    except Exception as e:
        # Return None if decryption fails
        return None

def encrypt_file_with_password(input_file_path, output_file_path, password):
    """Encrypt a file using AES-256-CBC with a password"""
    # Generate a random salt and IV
    salt = os.urandom(16)
    iv = os.urandom(16)
    
    # Derive key from password
    key, _ = derive_key(password, salt)
    
    # Read the input file
    with open(input_file_path, 'rb') as f:
        plaintext = f.read()
    
    # Pad the plaintext to be a multiple of 16 bytes (AES block size)
    padder = algorithms.AES.block_size - (len(plaintext) % algorithms.AES.block_size)
    plaintext += bytes([padder]) * padder
    
    # Create an encryptor object
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    
    # Encrypt the data
    ciphertext = encryptor.update(plaintext) + encryptor.finalize()
    
    # Write the salt, IV, and ciphertext to the output file
    with open(output_file_path, 'wb') as f:
        f.write(salt)
        f.write(iv)
        f.write(ciphertext)
        
    return True

def decrypt_file_with_password(input_file_path, output_file_path, password):
    """Decrypt a file using AES-256-CBC with a password"""
    try:
        # Read the encrypted file
        with open(input_file_path, 'rb') as f:
            # Read the salt (first 16 bytes)
            salt = f.read(16)
            # Read the IV (next 16 bytes)
            iv = f.read(16)
            # Read the rest as ciphertext
            ciphertext = f.read()
        
        # Derive key from password and salt
        key, _ = derive_key(password, salt)
        
        # Create a decryptor object
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        
        # Decrypt the data
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding
        padder = plaintext[-1]
        plaintext = plaintext[:-padder]
        
        # Write the decrypted data to the output file
        with open(output_file_path, 'wb') as f:
            f.write(plaintext)
            
        return True
    except Exception as e:
        # Return False if decryption fails
        return False 