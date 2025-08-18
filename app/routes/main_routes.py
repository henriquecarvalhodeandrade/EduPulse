from flask import Blueprint, render_template, request, redirect, url_for, session
from flask import flash
from werkzeug.utils import secure_filename
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso
from datetime import datetime
import pandas as pd
from .services import processar_importacao_alunos
from ..models import Aluno, Turma, Curso # Garanta que Turma está aqui
from datetime import datetime # Adicione este import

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

# NOVA ROTA PARA ADICIONAR ALUNO
@main_bp.route('/aluno/adicionar', methods=['GET', 'POST'])
def adicionar_aluno():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    # Se o método for POST, o formulário foi enviado
    if request.method == 'POST':
        try:
            # Coleta os dados do formulário
            matricula_id = request.form.get('matricula_id')
            nome_completo = request.form.get('nome_completo')
            turma_id = request.form.get('turma_id')
            
            # Validação simples
            if not matricula_id or not nome_completo or not turma_id:
                flash('Matrícula, Nome Completo e Turma são obrigatórios.', 'danger')
                return redirect(url_for('main_bp.adicionar_aluno'))

            # Cria a nova instância do Aluno
            novo_aluno = Aluno(
                matricula_id=matricula_id,
                nome_completo=nome_completo,
                turma_id=int(turma_id),
                cpf=request.form.get('cpf'),
                data_ingresso=datetime.strptime(request.form.get('data_ingresso'), '%Y-%m-%d').date() if request.form.get('data_ingresso') else None,
                data_nascimento=datetime.strptime(request.form.get('data_nascimento'), '%Y-%m-%d').date() if request.form.get('data_nascimento') else None,
                sexo=request.form.get('sexo'),
                cor_raca=request.form.get('cor_raca'),
                pcd= 'pcd' in request.form,
                escola_origem=request.form.get('escola_origem'),
                forma_ingresso=request.form.get('forma_ingresso'),
                status_academico=request.form.get('status_academico', 'Ativo')
            )
            
            db.session.add(novo_aluno)
            db.session.commit()
            
            flash('Aluno adicionado com sucesso!', 'success')
            return redirect(url_for('main_bp.listar_alunos'))

        except Exception as e:
            db.session.rollback()
            flash(f'Ocorreu um erro ao adicionar o aluno: {e}', 'danger')
            return redirect(url_for('main_bp.adicionar_aluno'))

    # Se o método for GET, apenas exibe o formulário
    # Busca todas as turmas para popular o menu dropdown no formulário
    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    return render_template('adicionar_aluno.html', turmas=turmas)

# NOVA ROTA PARA EDITAR ALUNO
@main_bp.route('/aluno/editar/<int:aluno_id>', methods=['GET', 'POST'])
def editar_aluno(aluno_id):
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    # Busca o aluno no banco de dados pelo ID fornecido na URL
    aluno = Aluno.query.get_or_404(aluno_id)
    
    # Se o método for POST, o formulário de edição foi enviado
    if request.method == 'POST':
        try:
            # Atualiza os campos do aluno com os dados do formulário
            aluno.matricula_id = request.form.get('matricula_id')
            aluno.nome_completo = request.form.get('nome_completo')
            aluno.turma_id = int(request.form.get('turma_id'))
            aluno.cpf = request.form.get('cpf')
            aluno.data_ingresso = datetime.strptime(request.form.get('data_ingresso'), '%Y-%m-%d').date() if request.form.get('data_ingresso') else None
            aluno.data_nascimento = datetime.strptime(request.form.get('data_nascimento'), '%Y-%m-%d').date() if request.form.get('data_nascimento') else None
            aluno.sexo = request.form.get('sexo')
            aluno.cor_raca = request.form.get('cor_raca')
            aluno.pcd = 'pcd' in request.form
            aluno.escola_origem = request.form.get('escola_origem')
            aluno.forma_ingresso = request.form.get('forma_ingresso')
            aluno.status_academico = request.form.get('status_academico')
            
            db.session.commit()
            flash('Aluno atualizado com sucesso!', 'success')
            return redirect(url_for('main_bp.listar_alunos'))

        except Exception as e:
            db.session.rollback()
            flash(f'Ocorreu um erro ao atualizar o aluno: {e}', 'danger')
            return redirect(url_for('main_bp.editar_aluno', aluno_id=aluno_id))

    # Se o método for GET, exibe o formulário preenchido com os dados do aluno
    turmas = Turma.query.join(Curso).order_by(Curso.nome, Turma.periodo).all()
    # Passamos o objeto 'aluno' para o template
    return render_template('editar_aluno.html', aluno=aluno, turmas=turmas)


@main_bp.route('/aluno/remover/<int:aluno_id>', methods=['POST'])
def remover_aluno(aluno_id):
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    try:
        # Busca o aluno pelo ID ou retorna um erro 404 se não encontrar
        aluno = Aluno.query.get_or_404(aluno_id)
        
        # Lógica de "Soft Delete": Altera o status em vez de deletar
        aluno.status_academico = 'Inativo'
        
        db.session.commit()
        flash('Aluno desativado com sucesso.', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'Ocorreu um erro ao desativar o aluno: {e}', 'danger')

    return redirect(url_for('main_bp.listar_alunos'))