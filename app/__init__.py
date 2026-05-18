# app/__init__.py

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# As extensões são criadas fora da factory
db = SQLAlchemy()
migrate = Migrate()

def create_app():
    """
    Cria e configura a instância da aplicação Flask (App Factory Pattern).
    """
    app = Flask(__name__)

    # --- MUDANÇA APLICADA ---
    # Carrega as configurações a partir de variáveis de ambiente para maior segurança.
    # O segundo argumento de os.environ.get() é um valor padrão para desenvolvimento.
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'uma-chave-secreta-muito-forte-e-dificil-de-adivinhar')
    db_url = os.environ.get('DATABASE_URL', "postgresql://postgres:#henR901.@localhost:5432/csp_dashboard")
    # Replit provides postgres:// but SQLAlchemy requires postgresql://
    if db_url.startswith('postgres://'):
        db_url = db_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializa as extensões com a aplicação
    db.init_app(app)
    migrate.init_app(app, db)

    # O with app.app_context() é importante para garantir que a app está disponível
    with app.app_context():
        # Importamos as rotas AQUI, depois de tudo estar configurado.
        from .routes.main_routes import main_bp
        from .routes.api_routes import api_bp
        
        app.register_blueprint(main_bp)
        app.register_blueprint(api_bp)

    return app
