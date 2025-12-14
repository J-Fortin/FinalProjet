from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager

db = SQLAlchemy()
DB_NAME = path.join(path.dirname(__file__), 'UserInfo.db')

# -------------------Create Application Factory-------------------

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'Meldo'
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    db.init_app(app)

    from .views import views
    from .auth import auth
    from .models import User, Company

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')

    create_database(app)

    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)
    @login_manager.user_loader
    def load_user(id):
        if isinstance(id, str) and '-' in id:
            prefix, real_id = id.split('-', 1)
            try:
                real_id = int(real_id)
            except ValueError:
                return None
            if prefix == 'User':
                return User.query.get(real_id)
            if prefix == 'Company':
                return Company.query.get(real_id)
            return None
        try:
            nid = int(id)
        except (TypeError, ValueError):
            return None
        user = User.query.get(nid)
        if user:
            return user
        return Company.query.get(nid)
    return app

def create_database(app):
    if not path.exists(DB_NAME):
        with app.app_context():
            db.create_all()
            # Create a default admin user (only if not present)
            try:
                from werkzeug.security import generate_password_hash
                from .models import User

                default_email = 'admin@local'
                default_username = 'admin'
                default_password = 'adminpass'

                if not User.query.filter_by(email=default_email).first():
                    u = User(email=default_email, UserName=default_username,
                             password=generate_password_hash(default_password),
                             is_admin=True, is_protected=True)
                    db.session.add(u)
                    db.session.commit()
                    print(f'Created default admin user: {default_email}')
            except Exception:
                pass

        print('Database Created!')




        