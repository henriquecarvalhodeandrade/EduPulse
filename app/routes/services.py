# app/routes/services.py

from datetime import datetime
from typing import Tuple
import pandas as pd
from werkzeug.datastructures import MultiDict
from .. import db
from ..models import Aluno, Turma, Curso


def _mapear_dados_do_formulario_para_aluno(aluno: Aluno, form_data: MultiDict) -> None:
    """
    Mapeia os dados de um formulário para um objeto Aluno.
    Usada tanto para criar quanto para atualizar, evitando duplicação.
    """
    aluno.matricula_id      = form_data.get('matricula_id')
    aluno.nome_completo     = form_data.get('nome_completo')
    aluno.turma_id          = int(form_data.get('turma_id'))
    aluno.cpf               = form_data.get('cpf')
    aluno.sexo              = form_data.get('sexo')
    aluno.cor_raca          = form_data.get('cor_raca')
    aluno.pcd               = 'pcd' in form_data
    aluno.escola_origem     = form_data.get('escola_origem')
    aluno.forma_ingresso    = form_data.get('forma_ingresso')
    aluno.status_academico  = form_data.get('status_academico', 'Ativo')
    aluno.estado_civil      = form_data.get('estado_civil')
    aluno.cidade_origem     = form_data.get('cidade_origem')

    # Campos numéricos
    aluno.ira = float(form_data.get('ira')) if form_data.get('ira') else None
    aluno.frequencia_periodo = (
        float(form_data.get('frequencia_periodo'))
        if form_data.get('frequencia_periodo') else None
    )
    aluno.renda_bruta_familiar = (
        float(form_data.get('renda_bruta_familiar'))
        if form_data.get('renda_bruta_familiar') else None
    )

    # Campos de data
    aluno.data_ingresso = (
        datetime.strptime(form_data.get('data_ingresso'), '%Y-%m-%d').date()
        if form_data.get('data_ingresso') else None
    )
    aluno.data_nascimento = (
        datetime.strptime(form_data.get('data_nascimento'), '%Y-%m-%d').date()
        if form_data.get('data_nascimento') else None
    )
    aluno.data_egresso = (
        datetime.strptime(form_data.get('data_egresso'), '%Y-%m-%d').date()
        if form_data.get('data_egresso') else None
    )


def criar_aluno_com_dados_do_formulario(form_data: MultiDict) -> None:
    novo_aluno = Aluno()
    _mapear_dados_do_formulario_para_aluno(novo_aluno, form_data)
    db.session.add(novo_aluno)
    db.session.commit()


def atualizar_aluno_com_dados_do_formulario(aluno: Aluno, form_data: MultiDict) -> None:
    _mapear_dados_do_formulario_para_aluno(aluno, form_data)
    db.session.commit()


def desativar_aluno(aluno: Aluno) -> None:
    aluno.status_academico = 'Inativo'
    db.session.commit()


def ativar_aluno(aluno: Aluno) -> None:
    aluno.status_academico = 'Ativo'
    db.session.commit()


# ---------------------------------------------------------------------------
# Importação CSV
# ---------------------------------------------------------------------------

def _atualizar_aluno_existente(aluno: Aluno, row: pd.Series) -> None:
    aluno.nome_completo    = row.get('nome_completo', aluno.nome_completo)
    aluno.status_academico = row.get('status_academico', aluno.status_academico)

    if 'data_egresso' in row and pd.notna(row['data_egresso']):
        aluno.data_egresso = datetime.strptime(row['data_egresso'], '%Y-%m-%d').date()
    if 'estado_civil' in row:
        aluno.estado_civil = row.get('estado_civil')
    if 'ira' in row and pd.notna(row['ira']):
        aluno.ira = float(row['ira'])
    if 'frequencia_periodo' in row and pd.notna(row['frequencia_periodo']):
        aluno.frequencia_periodo = float(row['frequencia_periodo'])
    if 'renda_bruta_familiar' in row and pd.notna(row['renda_bruta_familiar']):
        aluno.renda_bruta_familiar = float(row['renda_bruta_familiar'])


def _criar_novo_aluno(row: pd.Series, turma_id: int) -> Aluno:
    return Aluno(
        matricula_id        = row.get('matricula_id'),
        nome_completo       = row.get('nome_completo'),
        turma_id            = turma_id,
        cpf                 = row.get('cpf'),
        sexo                = row.get('sexo'),
        cor_raca            = row.get('cor_raca'),
        pcd                 = bool(row.get('pcd')),
        escola_origem       = row.get('escola_origem'),
        forma_ingresso      = row.get('forma_ingresso'),
        status_academico    = row.get('status_academico', 'Ativo'),
        estado_civil        = row.get('estado_civil'),
        cidade_origem       = row.get('cidade_origem'),
        renda_bruta_familiar = float(row['renda_bruta_familiar']) if pd.notna(row.get('renda_bruta_familiar')) else None,
        ira                 = float(row['ira']) if pd.notna(row.get('ira')) else None,
        frequencia_periodo  = float(row['frequencia_periodo']) if pd.notna(row.get('frequencia_periodo')) else None,
        data_ingresso       = datetime.strptime(row['data_ingresso'], '%Y-%m-%d').date() if row.get('data_ingresso') else None,
        data_nascimento     = datetime.strptime(row['data_nascimento'], '%Y-%m-%d').date() if row.get('data_nascimento') else None,
        data_egresso        = datetime.strptime(row['data_egresso'], '%Y-%m-%d').date() if row.get('data_egresso') else None,
    )


def processar_importacao_alunos(dataframe: pd.DataFrame) -> Tuple[int, int, list]:
    """
    Processa o DataFrame de importação.
    Retorna (adicionados, atualizados, erros) onde erros é uma lista de dicts
    com 'linha', 'matricula' e 'motivo' para cada registro pulado.
    """
    erros = []

    try:
        codigos_cursos_unicos = dataframe['curso_codigo'].dropna().unique().tolist()
        cursos_map = {
            c.codigo_curso: c
            for c in Curso.query.filter(Curso.codigo_curso.in_(codigos_cursos_unicos)).all()
        }
        turmas_map = {
            (t.curso_id, t.periodo, t.turno): t
            for t in Turma.query.all()
        }
        matriculas_existentes = dataframe['matricula_id'].dropna().unique().tolist()
        alunos_existentes_map = {
            a.matricula_id: a
            for a in Aluno.query.filter(Aluno.matricula_id.in_(matriculas_existentes)).all()
        }

        alunos_para_adicionar = []
        alunos_para_atualizar = []

        for idx, row in dataframe.iterrows():
            num_linha = idx + 2          # +2 para compensar cabeçalho e índice 0
            matricula = row.get('matricula_id', f'linha {num_linha}')

            curso_codigo = row.get('curso_codigo')
            curso = cursos_map.get(curso_codigo)
            if not curso:
                erros.append({
                    'linha': num_linha,
                    'matricula': matricula,
                    'motivo': f"Curso '{curso_codigo}' não encontrado no sistema.",
                })
                continue

            turno = row.get('turno') if pd.notna(row.get('turno')) else None
            periodo = row.get('turma_periodo')
            turma_key = (curso.id, periodo, turno)
            turma = turmas_map.get(turma_key)
            if not turma:
                erros.append({
                    'linha': num_linha,
                    'matricula': matricula,
                    'motivo': (
                        f"Turma não encontrada para o curso '{curso_codigo}', "
                        f"período '{periodo}', turno '{turno}'. "
                        "Verifique se o formato do período é AAAA.S (ex: 2023.1)."
                    ),
                })
                continue

            aluno_existente = alunos_existentes_map.get(str(matricula))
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

        return len(alunos_para_adicionar), len(alunos_para_atualizar), erros

    except Exception as e:
        db.session.rollback()
        raise e
