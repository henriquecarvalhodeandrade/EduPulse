from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'uma-chave-secreta-muito-forte-e-dificil-de-adivinhar'

    # Lembre-se de substituir 'sua_senha' pela sua senha real do PostgreSQL
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:#henR901.@localhost:5432/csp_dashboard'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate.init_app(app, db)
    
    with app.app_context():
        from .routes import main_routes, api_routes
        
        app.register_blueprint(main_routes.main_bp)
        app.register_blueprint(api_routes.api_bp)

        from . import models

    return app