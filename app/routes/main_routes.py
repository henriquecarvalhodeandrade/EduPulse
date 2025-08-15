from flask import Blueprint, render_template, request, redirect, url_for, session
from flask import flash
from werkzeug.utils import secure_filename
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso
from datetime import datetime
import pandas as pd
from .services import processar_importacao_alunos

main_bp = Blueprint('main_bp', __name__)

@main_bp.route('/')
def home():
    return render_template('index.html')

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['email'] == 'usuario@exemplo.com' and request.form['password'] == '1234':
            session['logged_in'] = True
            session['username'] = 'Analista da CPA'
            return redirect(url_for('main_bp.dashboard'))
        else:
            return render_template('login.html', error='Credenciais inválidas.')
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main_bp.home'))

@main_bp.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))
    return render_template('dashboard.html', username=session.get('username'))


@main_bp.route('/importar', methods=['GET', 'POST'])
def importar_dados():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    if request.method == 'POST':
        if 'arquivo_csv' not in request.files or request.files['arquivo_csv'].filename == '':
            flash('Nenhum arquivo selecionado.', 'danger')
            return redirect(request.url)

        file = request.files['arquivo_csv']
        if file and file.filename.endswith('.csv'):
            try:
                # 1. Lógica de WEB: Ler o arquivo e preparar os dados
                df = pd.read_csv(file, dtype={
                    'matricula_id': str,
                    'turma_periodo': str,
                    'cpf': str
                })
                df = df.astype(object).where(pd.notnull(df), None)

                # 2. Lógica de NEGÓCIO: Chamar o serviço para processar os dados
                adicionados, atualizados = processar_importacao_alunos(df)

                flash(f'Importação concluída! {adicionados} alunos adicionados e {atualizados} atualizados.', 'success')

            except Exception as e:
                # O serviço já fez o rollback, aqui só mostramos o erro
                flash(f'Ocorreu um erro ao processar o arquivo: {e}', 'danger')

            return redirect(url_for('main_bp.importar_dados'))

    return render_template('importar.html')

# NOVA ROTA PARA LISTAR OS ALUNOS
@main_bp.route('/alunos')
def listar_alunos():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))
    
    # Busca todos os alunos no banco de dados, ordenados pelo nome
    lista_de_alunos = Aluno.query.order_by(Aluno.nome_completo).all()
    
    return render_template('alunos.html', alunos=lista_de_alunos)