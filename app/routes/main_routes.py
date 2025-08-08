from flask import Blueprint, render_template, request, redirect, url_for, session

main_bp = Blueprint('main_bp', __name__)

@main_bp.route('/')
def home():
    return render_template('index.html')

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Lógica de autenticação simplificada
        if request.form['email'] == 'usuario@exemplo.com' and request.form['password'] == '1234':
            session['logged_in'] = True
            session['username'] = 'Analista da CPA'
            # CORREÇÃO: Redireciona para o endpoint do blueprint
            return redirect(url_for('main_bp.dashboard'))
        else:
            return render_template('login.html', error='Credenciais inválidas.')
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    # CORREÇÃO: Redireciona para o endpoint do blueprint
    return redirect(url_for('main_bp.home'))

@main_bp.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        # CORREÇÃO: Redireciona para o endpoint do blueprint
        return redirect(url_for('main_bp.login'))
    return render_template('dashboard.html', username=session.get('username'))