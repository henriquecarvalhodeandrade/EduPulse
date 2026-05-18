# app/routes/decorators.py

from functools import wraps
from flask import session, redirect, url_for, flash, jsonify, request

def login_required(f):
    """
    Decorador que exige autenticação para acessar uma rota de página.
    Redireciona para o login caso o usuário não esteja autenticado.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Por favor, faça o login para aceder a esta página.', 'warning')
            return redirect(url_for('main_bp.login'))
        return f(*args, **kwargs)
    return decorated_function


def api_login_required(f):
    """
    Decorador que exige autenticação para rotas de API.
    Retorna JSON 401 caso o usuário não esteja autenticado,
    em vez de redirecionar (pois são chamadas AJAX).
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return jsonify(error='Não autorizado. Faça o login para continuar.'), 401
        return f(*args, **kwargs)
    return decorated_function
