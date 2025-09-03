# app/routes/main_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from markupsafe import Markup
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso, User
from . import services
from .decorators import login_required

# Cria um Blueprint para rotas principais da aplicação.
main_bp = Blueprint('main_bp', __name__)


# --- Rotas de Autenticação e Páginas Estáticas ---

@main_bp.route('/')
def home():
    """Página inicial (index)."""
    return render_template('index.html')


@main_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Rota de registro de novos usuários.
    - GET: exibe formulário de registro.
    - POST: cria novo usuário se o e-mail ainda não existir.
    """
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Verifica se o e-mail já existe
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('O email fornecido já está em uso. Por favor, tente fazer o login ou use outro email.', 'warning')
            return render_template('register.html')
        else:
            new_user = User(email=email, senha=password)
            try:
                db.session.add(new_user)
                db.session.commit()
                flash('Conta criada com sucesso! Por favor, faça o login.', 'success')
                return redirect(url_for('main_bp.login'))
            except Exception as e:
                db.session.rollback()
                flash(f'Ocorreu um erro ao criar a conta: {e}', 'danger')
                return render_template('register.html')
    return render_template('register.html')


@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Rota de login.
    - GET: exibe formulário de login.
    - POST: valida credenciais, cria sessão e redireciona para o dashboard.
    """
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user and user.check_senha(password):
            # Cria sessão
            session['logged_in'] = True
            session['username'] = user.email
            return redirect(url_for('main_bp.dashboard'))
        else:
            flash('Credenciais inválidas. Verifique seu email e senha.', 'danger')
            return render_template('login.html')
    return render_template('login.html')


@main_bp.route('/logout')
def logout():
    """
    Finaliza a sessão do usuário.
    """
    session.clear()
    flash('Você foi desconectado com sucesso.', 'success')
    return redirect(url_for('main_bp.home'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """
    Página principal (dashboard) — só acessível para usuários logados.
    """
    return render_template('dashboard.html', username=session.get('username'))


# --- Nova rota de configurações ---
@main_bp.route('/configuracoes')
@login_required
def configuracoes():
    """
    Página de configurações do sistema (apenas usuários autenticados).
    """
    return render_template('configuracoes.html')


# --- Rotas de Gerenciamento de Alunos (CRUD) ---

@main_bp.route('/alunos')
@login_required
def listar_alunos():
    """
    Lista de alunos cadastrados.
    - Suporta ordenação por nome ou mais recente.
    """
    ordenacao = request.args.get('ordenacao', 'nome')
    if ordenacao == 'recente':
        query = Aluno.query.order_by(Aluno.id.desc())
    else:
        query = Aluno.query.order_by(Aluno.nome_completo)
    lista_de_alunos = query.all()
    return render_template('alunos.html', alunos=lista_de_alunos)


@main_bp.route('/aluno/adicionar', methods=['GET', 'POST'])
@login_required
def adicionar_aluno():
    """
    Adiciona um novo aluno ao banco.
    - GET: exibe formulário.
    - POST: cria aluno a partir dos dados enviados no formulário.
    """
    if request.method == 'POST':
        try:
            if not request.form.get('matricula_id') or not request.form.get('nome_completo') or not request.form.get('turma_id'):
                flash('Matrícula, Nome Completo e Turma são obrigatórios.', 'danger')
            else:
                services.criar_aluno_com_dados_do_formulario(request.form)
                flash('Aluno adicionado com sucesso!', 'success')
                return redirect(url_for('main_bp.listar_alunos'))
        except Exception as e:
            from .. import db
            db.session.rollback()
            flash(f'Ocorreu um erro ao adicionar o aluno: {e}', 'danger')

    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('adicionar_aluno.html', turmas=turmas)


@main_bp.route('/aluno/editar/<int:aluno_id>', methods=['GET', 'POST'])
@login_required
def editar_aluno(aluno_id):
    """
    Edita informações de um aluno existente.
    """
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


@main_bp.route('/aluno/toggle_status/<int:aluno_id>', methods=['POST'])
@login_required
def toggle_status_aluno(aluno_id):
    """
    Alterna o status do aluno (Ativo/Inativo).
    """
    try:
        aluno = Aluno.query.get_or_404(aluno_id)
        if aluno.status_academico == 'Inativo':
            services.ativar_aluno(aluno)
            flash('Aluno reativado com sucesso.', 'success')
        else:
            services.desativar_aluno(aluno)
            flash('Aluno desativado com sucesso.', 'success')
    except Exception as e:
        from .. import db
        db.session.rollback()
        flash(f'Ocorreu um erro ao alterar o status do aluno: {e}', 'danger')
    return redirect(url_for('main_bp.listar_alunos'))


# --- Rota de Importação de Alunos via CSV ---

@main_bp.route('/importar', methods=['GET', 'POST'])
@login_required
def importar_dados():
    """
    Importa dados de alunos a partir de um arquivo CSV.
    - Verifica formato do arquivo.
    - Processa dados com pandas.
    - Usa serviço para adicionar/atualizar alunos no banco.
    """
    if request.method == 'POST':
        if 'arquivo_csv' not in request.files or request.files['arquivo_csv'].filename == '':
            flash('Nenhum arquivo selecionado.', 'danger')
            return redirect(request.url)

        file = request.files['arquivo_csv']
        if file and file.filename.endswith('.csv'):
            try:
                # Lê CSV e normaliza dados
                df = pd.read_csv(file, dtype={'matricula_id': str, 'turma_periodo': str, 'cpf': str})
                df = df.astype(object).where(pd.notnull(df), None)

                # Processa importação
                adicionados, atualizados = services.processar_importacao_alunos(df)

                link_para_alunos = url_for('main_bp.listar_alunos', ordenacao='recente')
                mensagem_html = f"""
                    Importação concluída! {adicionados} alunos adicionados e {atualizados} atualizados. 
                    <a href="{link_para_alunos}" class="font-bold underline hover:text-green-900">Clique aqui para ver a lista.</a>
                """
                flash(Markup(mensagem_html), 'success')
            except Exception as e:
                flash(f'Ocorreu um erro ao processar o arquivo: {e}', 'danger')
            return redirect(url_for('main_bp.importar_dados'))

    return render_template('importar.html')
