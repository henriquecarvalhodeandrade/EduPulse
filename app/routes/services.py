# app/routes/services.py

from datetime import datetime
from typing import Tuple
import pandas as pd
from werkzeug.datastructures import MultiDict
from .. import db
from ..models import Aluno, Turma, Curso

# --- MUDANÇA: Nova função auxiliar para mapear dados ---
def _mapear_dados_do_formulario_para_aluno(aluno: Aluno, form_data: MultiDict) -> None:
    """
    Mapeia os dados de um formulário para um objeto Aluno.
    Esta função é usada tanto para criar quanto para atualizar alunos, evitando duplicação de código.
    """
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
    aluno.status_academico = form_data.get('status_academico', 'Ativo')
    aluno.data_egresso = datetime.strptime(form_data.get('data_egresso'), '%Y-%m-%d').date() if form_data.get('data_egresso') else None
    aluno.estado_civil = form_data.get('estado_civil')
    aluno.ira = float(form_data.get('ira')) if form_data.get('ira') else None

# --- Funções de Serviço para CRUD de Alunos (Refatoradas) ---

def criar_aluno_com_dados_do_formulario(form_data: MultiDict) -> None:
    """Cria uma nova instância de Aluno e preenche com dados do formulário."""
    novo_aluno = Aluno()
    _mapear_dados_do_formulario_para_aluno(novo_aluno, form_data)
    db.session.add(novo_aluno)
    db.session.commit()

def atualizar_aluno_com_dados_do_formulario(aluno: Aluno, form_data: MultiDict) -> None:
    """Atualiza um Aluno existente com dados do formulário."""
    _mapear_dados_do_formulario_para_aluno(aluno, form_data)
    db.session.commit()

def desativar_aluno(aluno: Aluno) -> None:
    """Define o status de um aluno como 'Inativo'."""
    aluno.status_academico = 'Inativo'
    db.session.commit()


# --- Funções de Serviço para Importação de CSV (sem alterações) ---

def _atualizar_aluno_existente(aluno: Aluno, dados_linha: pd.Series) -> None:
    """Atualiza um objeto Aluno existente com dados de uma linha do DataFrame."""
    aluno.nome_completo = dados_linha.get('nome_completo', aluno.nome_completo)
    aluno.status_academico = dados_linha.get('status_academico', aluno.status_academico)
    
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
        data_egresso=datetime.strptime(dados_linha['data_egresso'], '%Y-%m-%d').date() if dados_linha.get('data_egresso') else None,
        estado_civil=dados_linha.get('estado_civil'),
        ira=float(dados_linha.get('ira')) if dados_linha.get('ira') else None
    )

def processar_importacao_alunos(dataframe: pd.DataFrame) -> Tuple[int, int]:
    """Orquestra o processo de importação de alunos a partir de um DataFrame."""
    try:
        codigos_cursos_unicos = dataframe['curso_codigo'].dropna().unique().tolist()
        cursos_map = {c.codigo_curso: c for c in Curso.query.filter(Curso.codigo_curso.in_(codigos_cursos_unicos)).all()}
        
        turmas_map = { (t.curso_id, t.periodo, t.turno): t for t in Turma.query.all()}
        
        matriculas_existentes = dataframe['matricula_id'].dropna().unique().tolist()
        alunos_existentes_map = {a.matricula_id: a for a in Aluno.query.filter(Aluno.matricula_id.in_(matriculas_existentes)).all()}

        alunos_para_adicionar = []
        alunos_para_atualizar = []

        for index, row in dataframe.iterrows():
            curso = cursos_map.get(row.get('curso_codigo'))
            if not curso: continue

            turno = row.get('turno') if pd.notna(row.get('turno')) else None
            turma_key = (curso.id, row.get('turma_periodo'), turno)
            turma = turmas_map.get(turma_key)
            if not turma: continue
            
            aluno_existente = alunos_existentes_map.get(row.get('matricula_id'))
            
            if aluno_existente:
                _atualizar_aluno_existente(aluno_existente, row)
                alunos_para_atualizar.append(aluno_existente)
            else:
                novo_aluno = _criar_novo_aluno(row, turma.id)
                alunos_para_adicionar.append(novo_aluno)
        
        if alunos_para_adicionar:
            db.session.add_all(alunos_para_adicionar)
        
        if alunos_para_atualizar:
            db.session.add_all(alunos_para_atualizar)
            
        db.session.commit()

        return len(alunos_para_adicionar), len(alunos_para_atualizar)

    except Exception as e:
        db.session.rollback()
        raise e
