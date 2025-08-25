# app/routes/api_routes.py

from flask import Blueprint, jsonify, request
from sqlalchemy import func, extract, Subquery, select
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso

api_bp = Blueprint('api_bp', __name__, url_prefix='/api')

def _get_base_query_com_filtros() -> Subquery:
    query_base = db.session.query(Aluno).join(Turma).join(Curso)
    filtros_mapeados = {
        'curso': (Curso.nome, 'eq'), 'periodo': (Turma.periodo, 'eq'),
        'sexo': (Aluno.sexo, 'eq'), 'pcd': (Aluno.pcd, 'bool'),
        'escola': (Aluno.escola_origem, 'eq'), 'ingresso': (Aluno.forma_ingresso, 'eq'),
        'raca': (Aluno.cor_raca, 'eq'),
    }
    for nome_filtro, (campo_modelo, tipo_operacao) in filtros_mapeados.items():
        valor = request.args.get(nome_filtro)
        if valor:
            if tipo_operacao == 'bool':
                query_base = query_base.filter(campo_modelo == (valor.lower() == 'true'))
            elif tipo_operacao == 'eq':
                query_base = query_base.filter(campo_modelo == valor)
    return query_base.subquery()

def _calcular_e_formatar_dados_trajetoria(subquery: Subquery) -> dict:
    """
    Calcula e formata os dados para o gráfico de trajetória de coortes.
    """
    # MUDANÇA CRÍTICA: Executamos a consulta com SQLAlchemy e depois criamos o DataFrame.
    # Isto resolve o erro 'Query must be a string'.
    stmt = select(
        subquery.c.data_ingresso,
        subquery.c.data_egresso,
        subquery.c.status_academico
    )
    result_proxy = db.session.execute(stmt)
    # Obtém os nomes das colunas a partir do resultado da consulta
    column_names = result_proxy.keys()
    # Cria o DataFrame a partir dos resultados
    alunos_df = pd.DataFrame(result_proxy.fetchall(), columns=column_names)

    if alunos_df.empty or 'data_ingresso' not in alunos_df or alunos_df['data_ingresso'].isnull().all():
        return {}

    alunos_df['data_ingresso'] = pd.to_datetime(alunos_df['data_ingresso'])
    alunos_df['data_egresso'] = pd.to_datetime(alunos_df['data_egresso'], errors='coerce')
    alunos_df['ano_ingresso'] = alunos_df['data_ingresso'].dt.year
    
    alunos_df['duracao_anos'] = (alunos_df['data_egresso'] - alunos_df['data_ingresso']).dt.days / 365.25
    
    coortes = {}
    for ano, grupo in alunos_df.groupby('ano_ingresso'):
        total_na_coorte = len(grupo)
        if total_na_coorte == 0: continue

        anos_desde_ingresso = list(range(8))
        
        evadidos_acumulados, formados_acumulados = [], []
        
        for ano_analise in anos_desde_ingresso:
            evadidos = grupo[(grupo['status_academico'] == 'Evadido') & (grupo['duracao_anos'] <= ano_analise)].shape[0]
            formados = grupo[(grupo['status_academico'] == 'Formado') & (grupo['duracao_anos'] <= ano_analise)].shape[0]
            
            evadidos_acumulados.append((evadidos / total_na_coorte) * 100)
            formados_acumulados.append((formados / total_na_coorte) * 100)
            
        permanencia = [100 - e - f for e, f in zip(evadidos_acumulados, formados_acumulados)]
        
        coortes[int(ano)] = {
            'anos': anos_desde_ingresso,
            'permanencia_perc': permanencia,
            'evasao_perc': evadidos_acumulados,
            'conclusao_perc': formados_acumulados
        }
    return coortes

def _calcular_e_formatar_resposta_json(subquery: Subquery) -> dict:
    dados_cursos = db.session.query(Curso.nome, func.count(subquery.c.id)).join(Turma, Curso.id == Turma.curso_id).join(subquery, Turma.id == subquery.c.turma_id).group_by(Curso.nome).all()
    dados_status = db.session.query(subquery.c.status_academico, func.count(subquery.c.id)).group_by(subquery.c.status_academico).all()
    dados_evasao_curso = db.session.query(Curso.nome, func.count(subquery.c.id)).join(Turma, Curso.id == Turma.curso_id).join(subquery, Turma.id == subquery.c.turma_id).filter(subquery.c.status_academico == 'Evadido').group_by(Curso.nome).all()
    dados_trajetoria = _calcular_e_formatar_dados_trajetoria(subquery)

    return {
        'cursos_chart': {'labels': [i[0] for i in dados_cursos], 'data': [i[1] for i in dados_cursos]},
        'status_chart': {'labels': [i[0] for i in dados_status], 'data': [i[1] for i in dados_status]},
        'evasao_curso_chart': {'labels': [i[0] for i in dados_evasao_curso], 'data': [i[1] for i in dados_evasao_curso]},
        'trajetoria_coorte_chart': dados_trajetoria
    }

@api_bp.route('/opcoes_filtro')
def api_opcoes_filtro():
    try:
        query = db.session.query(Aluno).join(Turma).join(Curso)
        curso_selecionado = request.args.get('curso')
        if curso_selecionado:
            query = query.filter(Curso.nome == curso_selecionado)
        
        periodos_db = query.with_entities(Turma.periodo).distinct().order_by(Turma.periodo.desc()).all()
        sexos_db = query.with_entities(Aluno.sexo).distinct().filter(Aluno.sexo.isnot(None)).all()
        escolas_db = query.with_entities(Aluno.escola_origem).distinct().filter(Aluno.escola_origem.isnot(None)).all()
        ingressos_db = query.with_entities(Aluno.forma_ingresso).distinct().filter(Aluno.forma_ingresso.isnot(None)).all()
        racas_db = query.with_entities(Aluno.cor_raca).distinct().filter(Aluno.cor_raca.isnot(None)).all()
        
        cursos = []
        if not curso_selecionado:
            cursos_db = db.session.query(Curso.nome).distinct().order_by(Curso.nome).all()
            cursos = [item[0] for item in cursos_db]
            
        return jsonify({'cursos': cursos, 'periodos': [item[0] for item in periodos_db], 'sexos': [item[0] for item in sexos_db], 'escolas': [item[0] for item in escolas_db], 'ingressos': [item[0] for item in ingressos_db], 'racas': [item[0] for item in racas_db]})
    except Exception as e:
        print(f"Erro em /api/opcoes_filtro: {e}")
        return jsonify(error=f"Erro ao buscar opções de filtro: {e}"), 500

@api_bp.route('/dados_dashboard')
def api_dados_dashboard():
    try:
        dados_filtrados_subquery = _get_base_query_com_filtros()
        resposta_json = _calcular_e_formatar_resposta_json(dados_filtrados_subquery)
        return jsonify(resposta_json)
    except Exception as e:
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500
