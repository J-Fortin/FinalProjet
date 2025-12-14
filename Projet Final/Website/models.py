from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func

# -------------------Database Models-------------------

# -------------------Portfolio Model-------------------
class Portfolio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    Name = db.Column(db.String(50))
    date = db.Column(db.DateTime(timezone = True), default = func.now())
    description = db.Column(db.String(500))
    expertise = db.Column(db.String(500))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# -------------------User Model-------------------

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    UserName = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    is_admin = db.Column(db.Boolean, default=False)
    is_protected = db.Column(db.Boolean, default=False)
    portfolios = db.relationship('Portfolio')
    def get_id(self):
        return f'User-{self.id}'

# -------------------Company Model-------------------

class Company(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    CompanyName = db.Column(db.String(150))
    password = db.Column(db.String(150))
    def get_id(self):
        return f'Company-{self.id}'
    is_admin = db.Column(db.Boolean, default=False)
    is_protected = db.Column(db.Boolean, default=False)

# -------------------Message Model-------------------

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id_from = db.Column(db.Integer,db.ForeignKey('company.id'))
    user_id_to = db.Column(db.Integer)
    message = db.Column(db.String(150))
    time_stamp = db.Column(db.DateTime(timezone = True), default = func.now())
    company = db.relationship('Company')
