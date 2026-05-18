# app/__init__.py

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address, default_limits=[])


def create_app():
    """
    Cria e configura a instância da aplicação Flask (App Factory Pattern).
    """
    app = Flask(__name__)

    # --- SECRET KEY ---
    # Tenta SESSION_SECRET (Replit) e depois SECRET_KEY.
    # Sem chave definida a aplicação não sobe, evitando fallbacks inseguros.
    secret = os.environ.get('SESSION_SECRET') or os.environ.get('SECRET_KEY')
    if not secret:
        raise RuntimeError(
            'Nenhuma SECRET_KEY encontrada. '
            'Defina a variável de ambiente SECRET_KEY ou SESSION_SECRET.'
        )
    app.config['SECRET_KEY'] = secret

    # --- BANCO DE DADOS ---
    db_url = os.environ.get('DATABASE_URL', '')
    if db_url.startswith('postgres://'):
        db_url = db_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # --- FLASK-WTF (CSRF) ---
    app.config['WTF_CSRF_TIME_LIMIT'] = 3600

    # --- FLASK-TALISMAN (HTTP Security Headers) ---
    # Content Security Policy: permite apenas fontes explícitas.
    # 'unsafe-inline' é necessário pois os templates possuem scripts inline.
    csp = {
        'default-src': ["'self'"],
        'script-src': [
            "'self'",
            "'unsafe-inline'",
            'https://cdn.tailwindcss.com',
            'https://cdn.plot.ly',
            'https://cdn.jsdelivr.net',
        ],
        'style-src': [
            "'self'",
            "'unsafe-inline'",
            'https://cdn.jsdelivr.net',
            'https://fonts.googleapis.com',
        ],
        'img-src':  ["'self'", 'data:'],
        'font-src': ["'self'", 'https://cdn.jsdelivr.net', 'https://fonts.gstatic.com'],
        'connect-src': ["'self'"],
    }

    Talisman(
        app,
        force_https=False,              # O Replit gerencia HTTPS no proxy
        content_security_policy=csp,
        x_content_type_options=True,    # Previne MIME-type sniffing
        x_xss_protection=True,          # Header X-XSS-Protection
        referrer_policy='strict-origin-when-cross-origin',
        frame_options='SAMEORIGIN',     # Evita clickjacking
    )

    # --- INICIALIZAÇÃO DAS EXTENSÕES ---
    csrf.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)

    with app.app_context():
        from .routes.main_routes import main_bp
        from .routes.api_routes import api_bp

        app.register_blueprint(main_bp)
        app.register_blueprint(api_bp)

    return app
