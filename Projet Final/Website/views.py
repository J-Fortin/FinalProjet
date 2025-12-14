from flask import Blueprint, render_template, request, flash, jsonify, redirect, url_for
from flask_login import login_required, current_user
from .models import Portfolio, User, Company, Message
from . import db

views = Blueprint('views', __name__)

# -------------------route for home Page-------------------
@views.route('/', methods=['GET', 'POST'])
def about_us():
    return render_template("about_us.html", user=current_user)

# -------------------route for admin Page-------------------
@views.route('/admin', methods=['GET', 'POST'])
@login_required
def admin():
    user = User.query.filter_by().all()
    company = Company.query.filter_by().all()
    message = Message.query.filter_by().all()
    portfolio = Portfolio.query.filter_by().all()
    if not current_user.is_authenticated or not current_user.is_admin:
        flash('Access denied: Admins only.', category='error')
        if User.query.get(current_user.id):
            return redirect(url_for('views.portfolio'))
        elif Company.query.get(current_user.id):
            return redirect(url_for('views.home_inc'))
    return render_template("admin.html", users = user, companies = company, messages = message, portfolios = portfolio)

# -------------------route for portfolio Page-------------------
@views.route('/portfolio', methods=['GET', 'POST'])
@login_required
def portfolio():
    if current_user.is_protected:
        flash('Access denied: Main admin accounts cannot manage portfolios.', category='error')
        return redirect(url_for('views.admin'))
    if Company.query.get(current_user.id):
        flash('Access denied: Companies cannot manage portfolios.', category='error')
        return redirect(url_for('views.home_inc'))
    if request.method == 'POST':
        if current_user.portfolios and len(current_user.portfolios) >= 0:
            updtae_portfolio = Portfolio.query.filter_by(user_id=current_user.id).first()
            updtae_portfolio.Name = request.form.get('Name')
            updtae_portfolio.description = request.form.get('description')  
            updtae_portfolio.expertise = request.form.get('expertise')
            db.session.commit()
            flash('Portfolio updated!', category='success')
            return redirect(url_for('views.portfolio'))
        else:
            new_portfolio = Portfolio(Name=request.form.get('Name'), 
                                      description=request.form.get('description'), 
                                      expertise = request.form.get('expertise'), 
                                      user_id=current_user.id)
            db.session.add(new_portfolio)
            db.session.commit()
            flash('Portfolio added!', category='success')
    return render_template("portfolio.html",modify = request.args.get("modify", 0), user=current_user)

# -------------------route for message Page-------------------

@views.route('/message', methods=['GET', 'POST'])
@login_required
def message():
    if current_user.is_protected:
        flash('Access denied: Main admin accounts cannot receive message.', category='error')
        return redirect(url_for('views.admin'))
    if Company.query.get(current_user.id):
        flash('Access denied: Companies cannot view messages here.', category='error')
        return redirect(url_for('views.home_inc'))  
    messages = Message.query.filter_by(user_id_to=current_user.id).all()
    return render_template("message.html", messages = messages, user= current_user)

# -------------------route for home_inc Page-------------------

@views.route('/home_inc', methods=['GET', 'POST'])
@login_required
def home_inc():
    if current_user.is_protected:
        flash('Access denied: Main admin accounts cannot acces Company home page.', category='error')
        return redirect(url_for('views.admin'))
    if not Company.query.get(current_user.id):
        flash('Access denied: Only companies can view portfolios here.', category='error')
        return redirect(url_for('views.portfolio'))
    portfolio = Portfolio.query.all()
    return render_template("home_inc.html", portfolio=portfolio, user=current_user)

# -------------------route for send_message Page-------------------

@views.route('/send_message', methods=['GET', 'POST'])
@login_required
def send_message():
    user = User.query.filter_by().all()
    if current_user.is_protected:
        flash('Access denied: Main admin accounts cannot send a message.', category='error')
        return redirect(url_for('views.admin'))
    if user == current_user.id:
        flash('Access denied: Users cannot send messages here.', category='error')
        return redirect(url_for('views.portfolio'))
    if request.method == 'POST':
        user_id_to = request.form.get('user_id_to')
        if not user_id_to:
            flash('No recipient specified.', category='error')
            return redirect(url_for('views.home_inc'))
        user = User.query.filter_by(id=user_id_to).first()
        if not user:
            flash('Recipient user not found.', category='error')
            return redirect(url_for('views.home_inc'))
        message_text = request.form.get('message')
        if not message_text:
            flash('Message cannot be empty.', category='error')
            return redirect(url_for('views.send_message') + f'?user={user_id_to}')
        new_message = Message(company_id_from=current_user.id,
                              user_id_to=user_id_to,
                              message=message_text)
        db.session.add(new_message)
        db.session.commit()
        flash('Message sent!', category='success')
        return redirect(url_for('views.home_inc'))
    else:
        user_id = request.args.get('user') 
        if not user_id:
            flash('No user specified.', category='error')
            return redirect(url_for('views.home_inc'))
        user = User.query.filter_by(id=user_id).first()

        if not user:
            flash('User not found.', category='error')
            return redirect(url_for('views.home_inc'))
        return render_template("send_message.html",user = user)

# -------------------route for contact_us Page-------------------

@views.route('/contact_us', methods=['GET', 'POST'])
def contact():
    if not current_user.is_authenticated:
        pass
    elif current_user.is_protected:
        flash('Access denied: Main admin accounts cannot send a message to yourself.', category='error')
        return redirect(url_for('views.admin'))
    if request.method == 'POST':
        if current_user.is_authenticated:
            email = current_user.email
            user_id_from = current_user.id
            message_text = request.form.get('message')
            time_stamp = request.form.get('time_stamp')
            admin = "Admin"
            user = User.query.filter_by(email=email).first()
            company = Company.query.filter_by(email=email).first()
            if user:
                id_type = "U"
            elif company:
                id_type = "C"
            new_message = Message(user_id_to=admin,
                                  company_id_from=f"{user_id_from} ({id_type})",
                                  message=message_text, time_stamp=time_stamp)
            db.session.add(new_message)
            db.session.commit()
            flash('Message sent! We will get back to you shortly.', category='success')
            return redirect(url_for('views.contact'))
        else:
            user_id_from = request.form.get('email')
            message_text = request.form.get('message')
            time_stamp = request.form.get('time_stamp')
            admin = "Admin"
            user = User.query.filter_by(email=request.form.get('email')).first()
            company = Company.query.filter_by(email=request.form.get('email')).first()
            if user:
                user_id_from = f"{user.id}(U)"
            elif company:
                user_id_from = f"{company.id}(C)"
            new_message = Message(user_id_to = admin,
                                  company_id_from=f"(Guest) {user_id_from}",
                                  message=message_text, time_stamp=time_stamp)
            db.session.add(new_message)
            db.session.commit()
            flash('Message sent! We will get back to you shortly.', category='success')
            return redirect(url_for('views.contact'))
    return render_template("contact_us.html", user=current_user)
        


