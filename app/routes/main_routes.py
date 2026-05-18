# app/routes/main_routes.py

import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, Response
from markupsafe import Markup
import pandas as pd
from .. import db, limiter
from ..models import Aluno, Turma, Curso, User
from . import services
from .prediction_service import calcular_risco_evasao
from .decorators import login_required

main_bp = Blueprint('main_bp', __name__)


# ---------------------------------------------------------------------------
# Rotas públicas
# ---------------------------------------------------------------------------

@main_bp.route('/')
def home():
    return render_template('index.html')


@main_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit('10 per hour')
def register():
    if request.method == 'POST':
        email    = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('O email fornecido já está em uso.', 'warning')
            return render_template('register.html')
        db.session.add(User(email=email, senha=password))
        db.session.commit()
        flash('Conta criada com sucesso! Por favor, faça o login.', 'success')
        return redirect(url_for('main_bp.login'))
    return render_template('register.html')


@main_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit('20 per hour')
def login():
    if request.method == 'POST':
        email    = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_senha(password):
            session['logged_in'] = True
            session['username']  = user.email
            return redirect(url_for('main_bp.dashboard'))
        flash('Credenciais inválidas. Verifique seu email e senha.', 'danger')
    return render_template('login.html')


@main_bp.route('/logout')
def logout():
    session.clear()
    flash('Você foi desconectado com sucesso.', 'success')
    return redirect(url_for('main_bp.home'))


# ---------------------------------------------------------------------------
# Páginas internas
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
# Gerenciamento de Alunos (CRUD)
# ---------------------------------------------------------------------------

@main_bp.route('/alunos')
@login_required
def listar_alunos():
    ordenacao = request.args.get('ordenacao', 'nome')
    query = (
        Aluno.query.order_by(Aluno.id.desc())
        if ordenacao == 'recente'
        else Aluno.query.order_by(Aluno.nome_completo)
    )

    alunos_com_risco = []
    for aluno in query.all():
        risco_info = calcular_risco_evasao(aluno)
        alunos_com_risco.append({
            'aluno':       aluno,
            'risco_nivel': risco_info['nivel'],
            'risco_cor':   risco_info['cor'],
            'risco_pontos': risco_info['pontos'],
            'risco_fatores': risco_info['fatores'],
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
# Importação CSV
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
                df = pd.read_csv(
                    file,
                    dtype={'matricula_id': str, 'turma_periodo': str, 'cpf': str}
                )
                df = df.astype(object).where(pd.notnull(df), None)
                adicionados, atualizados, erros = services.processar_importacao_alunos(df)

                link = url_for('main_bp.listar_alunos', ordenacao='recente')
                msg = (
                    f'Importação concluída! <strong>{adicionados}</strong> alunos adicionados '
                    f'e <strong>{atualizados}</strong> atualizados. '
                    f'<a href="{link}" class="font-bold underline">Ver lista</a>'
                )
                flash(Markup(msg), 'success')

                if erros:
                    return render_template('importar.html', erros_importacao=erros)

            except Exception as e:
                flash(f'Erro ao processar o arquivo: {e}', 'danger')
        return redirect(url_for('main_bp.importar_dados'))
    return render_template('importar.html', erros_importacao=[])


# ---------------------------------------------------------------------------
# Exportação CSV
# ---------------------------------------------------------------------------

@main_bp.route('/exportar')
@login_required
def exportar_alunos():
    """Exporta a lista completa de alunos com nível de risco em formato CSV."""

    curso_filtro = request.args.get('curso')
    status_filtro = request.args.get('status')

    query = Aluno.query.join(Turma).join(Curso)
    if curso_filtro:
        query = query.filter(Curso.nome == curso_filtro)
    if status_filtro:
        query = query.filter(Aluno.status_academico == status_filtro)

    alunos = query.order_by(Aluno.nome_completo).all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        'Matrícula', 'Nome', 'Curso', 'Período', 'Turno',
        'Status', 'Risco', 'Pontuação', 'Fatores de Risco',
        'IRA', 'Frequência (%)', 'Renda Familiar',
        'Sexo', 'Cor/Raça', 'PCD', 'Escola de Origem',
        'Forma de Ingresso', 'Data de Ingresso',
    ])

    for aluno in alunos:
        risco = calcular_risco_evasao(aluno)
        writer.writerow([
            aluno.matricula_id,
            aluno.nome_completo,
            aluno.turma.curso.nome,
            aluno.turma.periodo,
            aluno.turma.turno or '',
            aluno.status_academico,
            risco['nivel'],
            risco['pontos'],
            ' | '.join(risco['fatores']) if risco['fatores'] else '',
            aluno.ira if aluno.ira is not None else '',
            aluno.frequencia_periodo if aluno.frequencia_periodo is not None else '',
            aluno.renda_bruta_familiar if aluno.renda_bruta_familiar is not None else '',
            aluno.sexo or '',
            aluno.cor_raca or '',
            'Sim' if aluno.pcd else 'Não',
            aluno.escola_origem or '',
            aluno.forma_ingresso or '',
            aluno.data_ingresso.strftime('%d/%m/%Y') if aluno.data_ingresso else '',
        ])

    output.seek(0)
    return Response(
        '\ufeff' + output.getvalue(),   # BOM para compatibilidade com Excel
        mimetype='text/csv; charset=utf-8',
        headers={
            'Content-Disposition': 'attachment; filename=relatorio_alunos_edupulse.csv'
        }
    )
