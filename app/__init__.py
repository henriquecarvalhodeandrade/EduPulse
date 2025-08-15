from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

# 1. As extensões são criadas aqui, mas ainda não estão ligadas a nenhuma aplicação.
db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.secret_key = 'uma-chave-secreta-muito-forte-e-dificil-de-adivinhar'

    # Configuração do banco de dados a partir do arquivo .flaskenv
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:#henR901.@localhost:5432/csp_dashboard'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 2. As extensões são conectadas à aplicação
    db.init_app(app)
    migrate.init_app(app, db)

    with app.app_context():
        # 3. Os modelos são importados DEPOIS que 'db' já foi inicializado
        from . import models

        # 4. As rotas (Blueprints) são registradas
        from .routes import main_routes, api_routes
        app.register_blueprint(main_routes.main_bp)
        app.register_blueprint(api_routes.api_bp)

    return app