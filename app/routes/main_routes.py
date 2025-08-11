from flask import Blueprint, render_template, request, redirect, url_for, session
from flask import flash
from werkzeug.utils import secure_filename
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso
from datetime import datetime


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

# NOVA ROTA PARA IMPORTAÇÃO DE DADOS
@main_bp.route('/importar', methods=['GET', 'POST'])
def importar_dados():
    if 'logged_in' not in session:
        return redirect(url_for('main_bp.login'))

    if request.method == 'POST':
        # Verifica se o post request tem o arquivo
        if 'arquivo_csv' not in request.files:
            flash('Nenhum arquivo selecionado.', 'danger')
            return redirect(request.url)
        
        file = request.files['arquivo_csv']
        
        if file.filename == '':
            flash('Nenhum arquivo selecionado.', 'danger')
            return redirect(request.url)

        if file and file.filename.endswith('.csv'):
            try:
                df = pd.read_csv(file)
                
                # Validação básica de colunas
                colunas_obrigatorias = ['matricula_id', 'nome_completo', 'curso_codigo', 'turma_periodo']
                if not all(col in df.columns for col in colunas_obrigatorias):
                    flash(f'Arquivo CSV inválido. Faltando uma ou mais colunas obrigatórias: {colunas_obrigatorias}', 'danger')
                    return redirect(request.url)
                
                alunos_adicionados = 0
                alunos_atualizados = 0
                
                for index, row in df.iterrows():
                    # Encontra o curso e a turma correspondentes
                    curso = Curso.query.filter_by(codigo_curso=row['curso_codigo']).first()
                    if not curso:
                        # Pula esta linha se o curso não for encontrado
                        continue 
                    
                    turma = Turma.query.filter_by(periodo=row['turma_periodo'], curso_id=curso.id).first()
                    if not turma:
                        # Pula esta linha se a turma não for encontrada
                        continue
                    
                    # Verifica se o aluno já existe
                    aluno = Aluno.query.filter_by(matricula_id=row['matricula_id']).first()
                    
                    if aluno: # Atualiza o aluno existente
                        aluno.nome_completo = row.get('nome_completo', aluno.nome_completo)
                        aluno.status_academico = row.get('status_academico', aluno.status_academico)
                        # Adicione outras atualizações de campo aqui
                        alunos_atualizados += 1
                    else: # Cria um novo aluno
                        novo_aluno = Aluno(
                            matricula_id=row['matricula_id'],
                            nome_completo=row['nome_completo'],
                            turma_id=turma.id,
                            cpf=row.get('cpf'),
                            data_ingresso=datetime.strptime(row['data_ingresso'], '%Y-%m-%d').date() if 'data_ingresso' in row and row['data_ingresso'] else None,
                            data_nascimento=datetime.strptime(row['data_nascimento'], '%Y-%m-%d').date() if 'data_nascimento' in row and row['data_nascimento'] else None,
                            sexo=row.get('sexo'),
                            cor_raca=row.get('cor_raca'),
                            pcd=bool(row.get('pcd')),
                            renda_bruta_familiar=float(row.get('renda_bruta_familiar', 0)),
                            escola_origem=row.get('escola_origem'),
                            forma_ingresso=row.get('forma_ingresso'),
                            status_academico=row.get('status_academico', 'Ativo')
                            # Adicione outros campos aqui
                        )
                        db.session.add(novo_aluno)
                        alunos_adicionados += 1
                
                db.session.commit()
                flash(f'Importação concluída! {alunos_adicionados} alunos adicionados e {alunos_atualizados} atualizados.', 'success')

            except Exception as e:
                db.session.rollback()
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