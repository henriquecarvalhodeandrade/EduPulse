# app/routes/decorators.py

from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    """
    Decorador que exige autenticação para acessar uma rota.

    - Verifica se a chave 'logged_in' está presente na sessão do Flask.
    - Caso o usuário não esteja logado:
        -> Exibe uma mensagem de aviso.
        -> Redireciona para a página de login.
    - Caso contrário, permite o acesso à rota normalmente.
    """
    @wraps(f)  # Mantém o nome e a docstring da função original
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Por favor, faça o login para aceder a esta página.', 'warning')
            return redirect(url_for('main_bp.login'))
        return f(*args, **kwargs)
    return decorated_function
