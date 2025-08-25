# app/routes/services.py

from datetime import datetime
from typing import Tuple
import pandas as pd
from werkzeug.datastructures import MultiDict
from .. import db
from ..models import Aluno, Turma, Curso

# --- Funções de Serviço para Importação de CSV (ATUALIZADAS) ---

def _atualizar_aluno_existente(aluno: Aluno, dados_linha: pd.Series) -> None:
    """Atualiza um objeto Aluno existente com dados de uma linha do DataFrame."""
    aluno.nome_completo = dados_linha.get('nome_completo', aluno.nome_completo)
    aluno.status_academico = dados_linha.get('status_academico', aluno.status_academico)
    
    # MUDANÇA: Atualiza os novos campos se eles existirem no CSV
    if 'data_egresso' in dados_linha and pd.notna(dados_linha['data_egresso']):
        aluno.data_egresso = datetime.strptime(dados_linha['data_egresso'], '%Y-%m-%d').date()
    if 'estado_civil' in dados_linha:
        aluno.estado_civil = dados_linha.get('estado_civil')
    if 'ira' in dados_linha and pd.notna(dados_linha['ira']):
        aluno.ira = float(dados_linha.get('ira'))

def _criar_novo_aluno(dados_linha: pd.Series, turma_id: int) -> Aluno:
    """Cria uma nova instância de Aluno a partir de uma linha do DataFrame."""
    return Aluno(
        matricula_id=dados_linha.get('matricula_id'),
        nome_completo=dados_linha.get('nome_completo'),
        turma_id=turma_id,
        cpf=dados_linha.get('cpf'),
        data_ingresso=datetime.strptime(dados_linha['data_ingresso'], '%Y-%m-%d').date() if dados_linha.get('data_ingresso') else None,
        data_nascimento=datetime.strptime(dados_linha['data_nascimento'], '%Y-%m-%d').date() if dados_linha.get('data_nascimento') else None,
        sexo=dados_linha.get('sexo'),
        cor_raca=dados_linha.get('cor_raca'),
        pcd=bool(dados_linha.get('pcd')),
        renda_bruta_familiar=float(dados_linha.get('renda_bruta_familiar') or 0.0),
        escola_origem=dados_linha.get('escola_origem'),
        forma_ingresso=dados_linha.get('forma_ingresso'),
        status_academico=dados_linha.get('status_academico', 'Ativo'),
        # MUDANÇA: Adiciona os novos campos ao criar um aluno
        data_egresso=datetime.strptime(dados_linha['data_egresso'], '%Y-%m-%d').date() if dados_linha.get('data_egresso') else None,
        estado_civil=dados_linha.get('estado_civil'),
        ira=float(dados_linha.get('ira')) if dados_linha.get('ira') else None
    )

def processar_importacao_alunos(dataframe: pd.DataFrame) -> Tuple[int, int]:
    """Orquestra o processo de importação de alunos a partir de um DataFrame."""
    alunos_adicionados = 0
    alunos_atualizados = 0
    try:
        for index, row in dataframe.iterrows():
            # MUDANÇA: A lógica da turma agora também deve considerar o turno, se disponível
            curso = Curso.query.filter_by(codigo_curso=row.get('curso_codigo')).first()
            if not curso: continue
            
            query_turma = Turma.query.filter_by(periodo=row.get('turma_periodo'), curso_id=curso.id)
            if 'turno' in row and pd.notna(row['turno']):
                query_turma = query_turma.filter_by(turno=row.get('turno'))
            turma = query_turma.first()

            if not turma: continue
            
            aluno_existente = Aluno.query.filter_by(matricula_id=row.get('matricula_id')).first()
            if aluno_existente:
                _atualizar_aluno_existente(aluno_existente, row)
                alunos_atualizados += 1
            else:
                novo_aluno = _criar_novo_aluno(row, turma.id)
                db.session.add(novo_aluno)
                alunos_adicionados += 1
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        raise e
    return alunos_adicionados, alunos_atualizados


# --- Funções de Serviço para CRUD de Alunos (sem alterações) ---
def criar_aluno_com_dados_do_formulario(form_data: MultiDict) -> None:
    novo_aluno = Aluno(
        matricula_id=form_data.get('matricula_id'),
        nome_completo=form_data.get('nome_completo'),
        turma_id=int(form_data.get('turma_id')),
        cpf=form_data.get('cpf'),
        data_ingresso=datetime.strptime(form_data.get('data_ingresso'), '%Y-%m-%d').date() if form_data.get('data_ingresso') else None,
        data_nascimento=datetime.strptime(form_data.get('data_nascimento'), '%Y-%m-%d').date() if form_data.get('data_nascimento') else None,
        sexo=form_data.get('sexo'),
        cor_raca=form_data.get('cor_raca'),
        pcd='pcd' in form_data,
        escola_origem=form_data.get('escola_origem'),
        forma_ingresso=form_data.get('forma_ingresso'),
        status_academico=form_data.get('status_academico', 'Ativo'),
        data_egresso=datetime.strptime(form_data.get('data_egresso'), '%Y-%m-%d').date() if form_data.get('data_egresso') else None,
        estado_civil=form_data.get('estado_civil'),
        ira=float(form_data.get('ira')) if form_data.get('ira') else None
    )
    db.session.add(novo_aluno)
    db.session.commit()

def atualizar_aluno_com_dados_do_formulario(aluno: Aluno, form_data: MultiDict) -> None:
    aluno.matricula_id = form_data.get('matricula_id')
    aluno.nome_completo = form_data.get('nome_completo')
    aluno.turma_id = int(form_data.get('turma_id'))
    aluno.cpf = form_data.get('cpf')
    aluno.data_ingresso = datetime.strptime(form_data.get('data_ingresso'), '%Y-%m-%d').date() if form_data.get('data_ingresso') else None
    aluno.data_nascimento = datetime.strptime(form_data.get('data_nascimento'), '%Y-%m-%d').date() if form_data.get('data_nascimento') else None
    aluno.sexo = form_data.get('sexo')
    aluno.cor_raca = form_data.get('cor_raca')
    aluno.pcd = 'pcd' in form_data
    aluno.escola_origem = form_data.get('escola_origem')
    aluno.forma_ingresso = form_data.get('forma_ingresso')
    aluno.status_academico = form_data.get('status_academico')
    aluno.data_egresso = datetime.strptime(form_data.get('data_egresso'), '%Y-%m-%d').date() if form_data.get('data_egresso') else None
    aluno.estado_civil = form_data.get('estado_civil')
    aluno.ira = float(form_data.get('ira')) if form_data.get('ira') else None
    db.session.commit()

def desativar_aluno(aluno: Aluno) -> None:
    aluno.status_academico = 'Inativo'
    db.session.commit()
