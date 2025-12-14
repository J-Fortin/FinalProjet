from flask import Blueprint, render_template, request, flash, redirect, url_for
from .models import User, Company, Message, Portfolio
from flask import jsonify
import json
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from flask_login import login_user, logout_user, login_required, current_user

auth = Blueprint('auth',__name__)

# ------------routes for login------------

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        flash('You are already logged in.', category='error')
        if current_user.is_protected:
            return redirect(url_for('views.admin'))
        elif User.query.get(current_user.id):
            return redirect(url_for('views.portfolio'))
        elif Company.query.get(current_user.id):
            return redirect(url_for('views.home_inc'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        company = Company.query.filter_by(email=email).first()
        admin_user = User.query.filter_by(email=email, is_admin=True).first()
        if admin_user and admin_user.is_protected:
            if check_password_hash(admin_user.password, password):
                flash('Admin logged in successfully!', category='success')
                login_user(admin_user, remember=False)
                return redirect(url_for('views.admin'))
            else:
                flash('Incorrect password for admin account, try again.', category='error')
                return redirect(url_for('auth.login'))
        elif admin_user:
            if check_password_hash(admin_user.password, password):
                flash('Admin logged in successfully!', category='success')
                login_user(admin_user, remember=False)
                return redirect(url_for('views.portfolio'))
            else:
                flash('Incorrect password for admin account, try again.', category='error')
                return redirect(url_for('auth.login'))
        elif user:
            if check_password_hash(user.password, password):
                flash('Logged in successfully!', category='success')
                login_user(user, remember=False)
                return redirect(url_for('views.portfolio'))
            else:
                flash('Incorrect password, try again.', category='error')
        elif company:
            if check_password_hash(company.password, password):
                flash('Company logged in successfully!', category='success')
                login_user(company, remember=False)
                return redirect(url_for('views.home_inc'))
            else:
                flash('Incorrect password for company account, try again.', category='error')
        else:
            flash('Email does not exist.', category='error')
    return render_template("login.html", user=current_user)

# ----------route for logout------------

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

# -------------routes to choice sign up type-----------

@auth.route('/Sign-Up-Choice', methods=['GET'])
def sign_up_choice():
    if current_user.is_authenticated:
        flash('You are already logged in.', category='error')
        if current_user.is_protected:
            return redirect(url_for('views.admin'))
        if User.query.get(current_user.id):
            return redirect(url_for('views.portfolio'))
        elif Company.query.get(current_user.id):
            return redirect(url_for('views.home_inc'))
    return render_template("sign_up_choice.html")

# --------routes for sign up has user-----------

@auth.route('/Sign-Up', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated and current_user.is_admin == False:
        flash('You are already logged in.', category='error')
        if User.query.get(current_user.id):
            return redirect(url_for('views.portfolio'))
        elif Company.query.get(current_user.id):
            return redirect(url_for('views.home_inc'))
    if request.method == 'POST':
        email = request.form.get('email')
        UserName = request.form.get('UserName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')
        user = User.query.filter_by(email=email).first()
        username = User.query.filter_by(UserName=UserName).first()
        company = Company.query.filter_by(email=email).first()
        if user or company:
            flash('Email already exists.', category='error')
            return redirect(url_for('auth.signup'))
        if username:
            flash('User Name already exists.', category='error')
            return redirect(url_for('auth.signup'))
        elif len(email) < 5:
            flash('Email must be greater than 4 characters.', category='error')
        elif len(UserName) < 2:
            flash('User Name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = User(email=email, UserName=UserName, password=generate_password_hash(password1))
            db.session.add(new_user)
            db.session.commit()
            if not current_user.is_authenticated:
                login_user(new_user, remember=False)
                flash('Account created!', category='success')
                return redirect(url_for('views.portfolio'))
            elif current_user.is_admin:
                flash(' You have create a user account ', category='success')
                return redirect(url_for('views.admin'))
    return render_template("sign_up.html", user=current_user)

# ----------routes for sign up has company-----------

@auth.route('/Sign-Up-Inc', methods=['GET', 'POST'])
def signup_inc():
    if current_user.is_authenticated and current_user.is_admin == False:
        flash('You are already logged in.', category='error')
        if User.query.get(current_user.id):
            return redirect(url_for('views.portfolio'))
        elif Company.query.get(current_user.id):
            return redirect(url_for('views.home_inc'))
    if request.method == 'POST':
        email = request.form.get('email')
        CompanyName = request.form.get('CompanyName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')
        company = Company.query.filter_by(email=email).first()
        user = User.query.filter_by(email=email).first()
        if company or user:
            flash('Email already exists.', category='error')
            return redirect(url_for('auth.signup_inc'))
        elif len(email) < 5:
            flash('Email must be greater than 4 characters.', category='error')
        elif len(CompanyName) < 2:
            flash('Company Name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = Company(email=email, CompanyName=CompanyName, password=generate_password_hash(password1),is_admin=False)
            db.session.add(new_user)
            db.session.commit()
            if not current_user.is_authenticated:
                login_user(new_user, remember=False)
                flash('Company Account created!', category='success')
                return redirect(url_for('views.home_inc'))
            elif current_user.is_admin:
                flash(' You have create a company account ', category='success')
                return redirect(url_for('views.admin'))
    return render_template("sign_up_inc.html", user=current_user)

# -------------------------------routes for admin actions----------------------------------------

# -----------routes for creating account-----------
@auth.route('/createAccount', methods=['POST'])
@login_required
def create_account():
    user = User.query.filter_by().all()
    company = Company.query.filter_by().all()
    if not current_user.is_admin:
        flash('Access denied: Admins only.', category='error')
        return redirect(url_for('views.about_us'))
    else:
        pass
# -----------routes for deleting portfolio-----------

@auth.route('/deletePortfolio', methods=['POST'])
@login_required
def delete_portfolio():
    portfolio = json.loads(request.data)
    portfolioId = portfolio['PortfolioId']
    portfolio = Portfolio.query.get(portfolioId)
    if portfolio:
        if current_user.is_admin:
            db.session.delete(portfolio)
            db.session.commit()
        elif portfolio.user_id == current_user.id:
            db.session.delete(portfolio)
            db.session.commit()
    return jsonify({})

# -----------routes for deleting message-----------

@auth.route('/deleteMessage', methods=['POST'])
@login_required
def delete_message(): 
    message = json.loads(request.data)
    messageId = message['messageId']
    message = Message.query.get(messageId)
    if message:
        if  current_user.is_admin:
            db.session.delete(message)
            db.session.commit()
        elif message.user_id_to == current_user.id:
            db.session.delete(message)
            db.session.commit()
    return jsonify({})

# -----------routes for deleting user-----------

@auth.route('/deleteUser', methods=['POST'])
@login_required
def delete_user():
    user_data = json.loads(request.data)
    user_id = user_data['userId']
    user = User.query.get(user_id)
    if not user:
        flash('User not found', 'error')
    elif user.is_protected:
        flash('This account cannot be deleted.', 'error')
    else:
        db.session.delete(user)
        db.session.commit()
        flash('User deleted', 'success')
    return jsonify({})

# -----------routes for deleting company-----------

@auth.route('/deleteCompany', methods=['POST'])
@login_required
def delete_company():
    company_data = json.loads(request.data)
    company_id = company_data['companyId']
    company = Company.query.get(company_id)
    if company:
        db.session.delete(company)
        db.session.commit()
        flash('Company deleted', 'success')
    return jsonify({})

# -----------routes for changing password-----------

@auth.route('/changepassword', methods=['GET','POST'])
@login_required
def changepassword():
    if request.method == 'POST':
        if current_user.is_admin:
            user_id = request.form.get('user')
            user = User.query.filter_by(UserName=user_id).first()
            company = Company.query.filter_by(CompanyName=user_id).first()
            if user:
                new_password = request.form.get('newPassword')
                current_password = request.form.get('currentPassword')
                confirm_password = request.form.get('confirmNewPassword')
                if not check_password_hash(current_user.password, current_password):
                    flash('Current password is incorrect.', category='error')
                    return redirect(url_for('auth.changepassword')+ '?user=' + user_id)
                elif len(new_password) < 7:
                    flash('New password must be at least 7 characters long.', category='error')
                    return redirect(url_for('auth.changepassword')+ '?user=' + user_id)
                elif new_password == current_password:
                    flash('New password must be different from the current password.', category='error')
                    return redirect(url_for('auth.changepassword')+ '?user=' + user_id)
                elif new_password != confirm_password:
                    flash('New passwords do not match.', category='error')
                    return redirect(url_for('auth.changepassword')+ '?user=' + user_id)
                else:
                    user.password = generate_password_hash(new_password)
                    db.session.commit()
                    flash('Password changed successfully!', category='success') 
                    return redirect(url_for('views.admin'))
            elif company:
                new_password = request.form.get('newPassword')
                current_password = request.form.get('currentPassword')
                if not check_password_hash(current_user.password, current_password):
                    flash('Current password is incorrect.', category='error')
                elif len(new_password) < 7:
                    flash('New password must be at least 7 characters long.', category='error')
                    print("Password too short")
                elif new_password == current_password:
                    flash('New password must be different from the current password.', category='error')
                    return redirect(url_for('auth.changepassword')+ '?user=' + user_id)
                else:
                    company.password = generate_password_hash(new_password)
                    db.session.commit()
                    flash('Password changed successfully!', category='success') 
                    return redirect(url_for('views.admin'))
            else:
                flash('Please specify a valid user or company to change the password for.', category='error')
        elif current_user.is_authenticated:
            current_password = request.form.get('currentPassword')
            new_password = request.form.get('newPassword')
            confirm_password = request.form.get('confirmNewPassword')
            if not check_password_hash(current_user.password, current_password):
                flash('Current password is incorrect.', category='error')
            elif new_password != confirm_password:
                flash('New passwords do not match.', category='error')
            elif len(new_password) < 7:
                flash('New password must be at least 7 characters long.', category='error')
            elif new_password == current_password:
                flash('New password must be different from the current password.', category='error')
            else:
                current_user.password = generate_password_hash(new_password)
                db.session.commit()
                flash('Password changed successfully!', category='success')
                return redirect(url_for('views.portfolio'))
        else:
            flash('You must be logged in to change your password.', category='error')
    return render_template("changepassword.html", user=current_user)

# -----------routes for promoting to admin-----------

@auth.route('/promoteToAdmin', methods=['POST'])
@login_required
def promote_to_admin():
    user_data = json.loads(request.data)
    user_id = user_data['userId']
    user = User.query.get(user_id)
    if not user:
        flash('User not found', 'error')
    elif user.is_admin:
        flash('User is already an admin', 'error')
    elif user:
        user.is_admin = True
        db.session.commit()
        flash('User promoted to admin', 'success')
    return jsonify({})

# -----------routes for demoting from admin-----------

@auth.route('/demoteFromAdmin', methods=['POST'])
@login_required
def demote_from_admin():
    user_data = json.loads(request.data)
    user_id = user_data['userId']
    user = User.query.get(user_id)
    if not user:
        flash('User not found', 'error')
    elif not user.is_admin:
        flash('User is not an admin', 'error')
    elif user.is_protected:
        flash('This admin account cannot be demoted.', 'error')
    elif current_user.is_admin == False:
        flash('You do not have permission to demote admins.', 'error')
    else:
        user.is_admin = False
        db.session.commit()
        flash('User demoted from admin', 'success')
    return jsonify({})
    