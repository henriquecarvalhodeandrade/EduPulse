# app/routes/main_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import pandas as pd

# Importa os modelos e o módulo de serviços. Não importamos 'db' diretamente aqui.
from ..models import Aluno, Turma, Curso
from . import services

# A criação do Blueprint deve vir DEPOIS dos imports essenciais.
main_bp = Blueprint('main_bp', __name__)

# --- Rotas de Autenticação e Páginas Estáticas ---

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
            flash('Credenciais inválidas.', 'danger')
            return render_template('login.html')
    return render_template('login.html')

@main_bp.route('/logout')
def logout():
    session.clear()
    flash('Você foi desconectado com sucesso.', 'success')
    return redirect(url_for('main_bp.home'))

@main_bp.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))
    return render_template('dashboard.html', username=session.get('username'))

# --- Rotas de Gerenciamento de Alunos (CRUD) ---

@main_bp.route('/alunos')
def listar_alunos():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))
    
    lista_de_alunos = Aluno.query.order_by(Aluno.nome_completo).all()
    return render_template('alunos.html', alunos=lista_de_alunos)

@main_bp.route('/aluno/adicionar', methods=['GET', 'POST'])
def adicionar_aluno():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    if request.method == 'POST':
        try:
            if not request.form.get('matricula_id') or not request.form.get('nome_completo') or not request.form.get('turma_id'):
                flash('Matrícula, Nome Completo e Turma são obrigatórios.', 'danger')
            else:
                services.criar_aluno_com_dados_do_formulario(request.form)
                flash('Aluno adicionado com sucesso!', 'success')
                return redirect(url_for('main_bp.listar_alunos'))
        except Exception as e:
            # O serviço já faz rollback, mas adicionamos aqui por segurança
            from .. import db
            db.session.rollback()
            flash(f'Ocorreu um erro ao adicionar o aluno: {e}', 'danger')
    
    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('adicionar_aluno.html', turmas=turmas)

@main_bp.route('/aluno/editar/<int:aluno_id>', methods=['GET', 'POST'])
def editar_aluno(aluno_id):
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    aluno = Aluno.query.get_or_404(aluno_id)
    
    if request.method == 'POST':
        try:
            services.atualizar_aluno_com_dados_do_formulario(aluno, request.form)
            flash('Aluno atualizado com sucesso!', 'success')
            return redirect(url_for('main_bp.listar_alunos'))
        except Exception as e:
            from .. import db
            db.session.rollback()
            flash(f'Ocorreu um erro ao atualizar o aluno: {e}', 'danger')

    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('editar_aluno.html', aluno=aluno, turmas=turmas)

@main_bp.route('/aluno/remover/<int:aluno_id>', methods=['POST'])
def remover_aluno(aluno_id):
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    try:
        aluno = Aluno.query.get_or_404(aluno_id)
        services.desativar_aluno(aluno)
        flash('Aluno desativado com sucesso.', 'success')
    except Exception as e:
        from .. import db
        db.session.rollback()
        flash(f'Ocorreu um erro ao desativar o aluno: {e}', 'danger')

    return redirect(url_for('main_bp.listar_alunos'))

# --- Rota de Importação ---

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
                df = pd.read_csv(file, dtype={'matricula_id': str, 'turma_periodo': str, 'cpf': str})
                df = df.astype(object).where(pd.notnull(df), None)
                
                adicionados, atualizados = services.processar_importacao_alunos(df)
                
                flash(f'Importação concluída! {adicionados} alunos adicionados e {atualizados} atualizados.', 'success')
            except Exception as e:
                flash(f'Ocorreu um erro ao processar o arquivo: {e}', 'danger')
            return redirect(url_for('main_bp.importar_dados'))

    return render_template('importar.html')
