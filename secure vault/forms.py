from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, SelectMultipleField, TextAreaField, RadioField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', 
                          validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email',
                       validators=[DataRequired(), Email()])
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm Password',
                                    validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username is already taken. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email is already registered. Please use a different one.')

class LoginForm(FlaskForm):
    username = StringField('Username',
                          validators=[DataRequired()])
    password = PasswordField('Password',
                            validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class OTPForm(FlaskForm):
    otp_code = StringField('Enter OTP Code',
                          validators=[DataRequired(), Length(min=6, max=6)])
    submit = SubmitField('Verify')

class FileUploadForm(FlaskForm):
    file = FileField('Select File', 
                    validators=[
                        FileRequired(),
                        FileAllowed(['txt', 'pdf', 'doc', 'docx', 'xls', 'xlsx', 'jpg', 'jpeg', 'png', 'zip'], 
                                   'Only common file types are allowed!')
                    ])
    is_public = BooleanField('Share with all users')
    share_with = SelectMultipleField('Share with specific users', coerce=int)
    submit = SubmitField('Upload')

class FileShareForm(FlaskForm):
    users = SelectMultipleField('Share with users', coerce=int)
    is_public = BooleanField('Share with all users')
    submit = SubmitField('Share')

class TextCryptoForm(FlaskForm):
    operation = RadioField('Operation', 
                         choices=[('encrypt', 'Encrypt'), ('decrypt', 'Decrypt')],
                         default='encrypt',
                         validators=[DataRequired()])
    text = TextAreaField('Text', 
                        validators=[DataRequired()],
                        render_kw={"rows": 5, "cols": 50})
    password = PasswordField('Password', 
                           validators=[DataRequired(), Length(min=8)],
                           description="Enter a secure password for encryption/decryption")
    submit = SubmitField('Process')

class FileCryptoForm(FlaskForm):
    operation = RadioField('Operation', 
                         choices=[('encrypt', 'Encrypt'), ('decrypt', 'Decrypt')],
                         default='encrypt',
                         validators=[DataRequired()])
    file = FileField('Select File', 
                    validators=[
                        FileRequired()
                    ])
    password = PasswordField('Password', 
                           validators=[DataRequired(), Length(min=8)],
                           description="Enter a secure password for encryption/decryption")
    submit = SubmitField('Process File') 