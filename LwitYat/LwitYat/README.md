# Lwit Yat - Flask Marijuana Store App

A minimalistic marijuana products store built with Flask, suitable for free hosting on PythonAnywhere.

## Features
- Product catalog (up to 50 items)
- Categories and search
- Shopping cart
- Order placement with KYC (name, phone, location, delivery time)
- Admin panel (multiple admins)
- Email notifications to all admins on new order
- Minimal, mobile-friendly UI

## Setup
1. Clone/download this repo.
2. Create a virtual environment and install dependencies:
   ```
   python -m venv venv
   venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```
3. Set environment variables for email (see below).
4. Initialize the database:
   ```
   python setup_admin.py
   ```
5. Run the app:
   ```
   python app.py
   ```

## Email Setup
Set these environment variables (or edit `app.py` for dev):
- `MAIL_SERVER` (e.g. smtp.gmail.com)
- `MAIL_PORT` (e.g. 587)
- `MAIL_USE_TLS` (1 or 0)
- `MAIL_USERNAME` (your email)
- `MAIL_PASSWORD` (your email password or app password)
- `ADMINS` (comma-separated list of admin emails)

## PythonAnywhere Deployment
- Upload your files
- Set environment variables in the web app config
- Point WSGI file to `app.py`
- Use the built-in SQLite database or configure MySQL

## Testing
- Add products and categories via the admin panel
- Place test orders
- Check admin email notifications

## Admin Access
- **Username:** `admin`
- **Password:** `admin123`
- **URL:** `http://localhost:5000/admin/login`

## References
- [Flask Mega-Tutorial: Email Support](https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-x-email-support)
- [RoyTuts: Send Bulk Emails with Flask](https://roytuts.com/how-to-send-bulk-emails-with-attachments-using-python-and-flask/) 