from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, TextAreaField, IntegerField, SelectField, SubmitField, FileField
from wtforms.validators import DataRequired, Length, Email, NumberRange

class AdminLoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class ProductForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=128)])
    description = TextAreaField('Description')
    price = FloatField('Price', validators=[DataRequired(), NumberRange(min=0)])
    discount_price = FloatField('Discount Price', validators=[NumberRange(min=0)], default=None)
    category = SelectField('Category', coerce=int)
    image = FileField('Product Image')  # New field for image upload
    submit = SubmitField('Save')

class CategoryForm(FlaskForm):
    name = StringField('Category Name', validators=[DataRequired(), Length(max=64)])
    submit = SubmitField('Save')

class OrderForm(FlaskForm):
    customer_name = StringField('Name', validators=[DataRequired(), Length(max=128)])
    customer_phone = StringField('Phone', validators=[DataRequired(), Length(max=32)])
    customer_location = StringField('Location', validators=[DataRequired(), Length(max=256)])
    delivery_time = StringField('Preferred Delivery Time', validators=[DataRequired(), Length(max=64)])
    submit = SubmitField('Place Order') 