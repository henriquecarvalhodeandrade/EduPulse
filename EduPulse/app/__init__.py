from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# Inicializa as extensões, mas sem associá-las a uma aplicação ainda
db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'uma-chave-secreta-muito-forte-e-dificil-de-adivinhar'

    # --- CONFIGURAÇÃO DO BANCO DE DADOS POSTGRESQL ---
    # Formato da URL: postgresql://[usuário]:[senha]@[host]:[porta]/[nome_do_banco]
    # Lembre-se de substituir 'sua_senha' pela senha que você criou na instalação.
    # O nome do banco é 'csp_dashboard', como você definiu.
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:#henR901.@localhost:5432/csp_dashboard'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False # Desativa um aviso desnecessário

    # Associa as extensões à nossa instância da aplicação
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Importa e registra os blueprints
    with app.app_context():
        from .routes import main_routes, api_routes
        
        app.register_blueprint(main_routes.main_bp)
        app.register_blueprint(api_routes.api_bp)

        # Importa os modelos para que o Flask-Migrate os reconheça
        from . import models

    return app