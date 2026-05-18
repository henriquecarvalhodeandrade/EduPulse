# app/routes/main_routes.py

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from markupsafe import Markup
import pandas as pd
from .. import db, limiter
from ..models import Aluno, Turma, Curso, User
from . import services
from .prediction_service import calcular_risco_evasao
from .decorators import login_required

main_bp = Blueprint('main_bp', __name__)


# ---------------------------------------------------------------------------
# Rotas públicas (autenticação)
# ---------------------------------------------------------------------------

@main_bp.route('/')
def home():
    return render_template('index.html')


@main_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit('10 per hour')
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('O email fornecido já está em uso. Por favor, tente fazer o login ou use outro email.', 'warning')
            return render_template('register.html')
        new_user = User(email=email, senha=password)
        db.session.add(new_user)
        db.session.commit()
        flash('Conta criada com sucesso! Por favor, faça o login.', 'success')
        return redirect(url_for('main_bp.login'))
    return render_template('register.html')


@main_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit('20 per hour')
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_senha(password):
            session['logged_in'] = True
            session['username'] = user.email
            return redirect(url_for('main_bp.dashboard'))
        flash('Credenciais inválidas. Verifique seu email e senha.', 'danger')
    return render_template('login.html')


@main_bp.route('/logout')
def logout():
    session.clear()
    flash('Você foi desconectado com sucesso.', 'success')
    return redirect(url_for('main_bp.home'))


# ---------------------------------------------------------------------------
# Rotas protegidas — páginas internas
# ---------------------------------------------------------------------------

@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', username=session.get('username'))


@main_bp.route('/configuracoes')
@login_required
def configuracoes():
    return render_template('configuracoes.html')


# ---------------------------------------------------------------------------
# Rotas de Gerenciamento de Alunos (CRUD)
# ---------------------------------------------------------------------------

@main_bp.route('/alunos')
@login_required
def listar_alunos():
    ordenacao = request.args.get('ordenacao', 'nome')
    if ordenacao == 'recente':
        query = Aluno.query.order_by(Aluno.id.desc())
    else:
        query = Aluno.query.order_by(Aluno.nome_completo)

    lista_de_alunos = query.all()

    alunos_com_risco = []
    for aluno in lista_de_alunos:
        risco_info = calcular_risco_evasao(aluno)
        alunos_com_risco.append({
            'aluno': aluno,
            'risco_nivel': risco_info['nivel'],
            'risco_cor': risco_info['cor']
        })

    return render_template('alunos.html', alunos_com_risco=alunos_com_risco)


@main_bp.route('/aluno/adicionar', methods=['GET', 'POST'])
@login_required
def adicionar_aluno():
    if request.method == 'POST':
        services.criar_aluno_com_dados_do_formulario(request.form)
        flash('Aluno adicionado com sucesso!', 'success')
        return redirect(url_for('main_bp.listar_alunos'))
    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('adicionar_aluno.html', turmas=turmas)


@main_bp.route('/aluno/editar/<int:aluno_id>', methods=['GET', 'POST'])
@login_required
def editar_aluno(aluno_id):
    aluno = Aluno.query.get_or_404(aluno_id)
    if request.method == 'POST':
        services.atualizar_aluno_com_dados_do_formulario(aluno, request.form)
        flash('Aluno atualizado com sucesso!', 'success')
        return redirect(url_for('main_bp.listar_alunos'))
    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('editar_aluno.html', aluno=aluno, turmas=turmas)


@main_bp.route('/aluno/toggle_status/<int:aluno_id>', methods=['POST'])
@login_required
def toggle_status_aluno(aluno_id):
    aluno = Aluno.query.get_or_404(aluno_id)
    if aluno.status_academico == 'Inativo':
        services.ativar_aluno(aluno)
        flash('Aluno reativado com sucesso.', 'success')
    else:
        services.desativar_aluno(aluno)
        flash('Aluno desativado com sucesso.', 'success')
    return redirect(url_for('main_bp.listar_alunos'))


# ---------------------------------------------------------------------------
# Rota de Importação
# ---------------------------------------------------------------------------

@main_bp.route('/importar', methods=['GET', 'POST'])
@login_required
def importar_dados():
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
                link_para_alunos = url_for('main_bp.listar_alunos', ordenacao='recente')
                mensagem_html = (
                    f'Importação concluída! {adicionados} alunos adicionados e {atualizados} atualizados. '
                    f'<a href="{link_para_alunos}" class="font-bold underline hover:text-green-900">'
                    f'Clique aqui para ver a lista.</a>'
                )
                flash(Markup(mensagem_html), 'success')
            except Exception as e:
                flash(f'Ocorreu um erro ao processar o arquivo: {e}', 'danger')
        return redirect(url_for('main_bp.importar_dados'))
    return render_template('importar.html')
