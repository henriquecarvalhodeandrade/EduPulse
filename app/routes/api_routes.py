# app/routes/api_routes.py

from flask import Blueprint, jsonify, request
from sqlalchemy import func, Subquery, select
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso
import traceback
from datetime import date
from .prediction_service import calcular_risco_evasao

api_bp = Blueprint('api_bp', __name__, url_prefix='/api')

def date_to_semester(dt: date) -> str:
    if not isinstance(dt, date): return None
    semester = 1 if dt.month <= 6 else 2
    return f"{dt.year}.{semester}"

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

# --- MUDANÇA APLICADA: Versão mais segura da lógica de cálculo ---
def _calcular_e_formatar_dados_trajetoria(subquery: Subquery) -> dict:
    stmt = (
        select(
            Turma.periodo.label('semestre_ingresso'),
            subquery.c.status_academico,
            subquery.c.data_egresso,
        )
        .join(Turma, subquery.c.turma_id == Turma.id)
        .where(Turma.periodo.like('%.1'))
    )

    result_proxy = db.session.execute(stmt)
    alunos_df = pd.DataFrame(result_proxy.fetchall(), columns=result_proxy.keys())

    if alunos_df.empty:
        return {'dados_por_ano': {}, 'anos_de_estudo_disponiveis': []}
    
    alunos_df['semestre_egresso'] = alunos_df['data_egresso'].apply(date_to_semester)
    
    dados_por_ano = {}
    
    for semestre_ingresso, grupo in alunos_df.groupby('semestre_ingresso'):
        ano_ingresso_str = semestre_ingresso.split('.')[0]
        ano_ingresso_int = int(ano_ingresso_str)
        total_na_coorte = len(grupo)
        if total_na_coorte == 0: continue

        dados_por_ano[ano_ingresso_str] = {}
        
        # Analisa até 6 anos de estudo para acomodar todos os cursos.
        for ano_de_estudo in range(1, 7):
            semestre_par = ano_de_estudo * 2
            semestre_impar = semestre_par - 1
            
            # Converte para os semestres letivos reais da turma
            sem_1_real = f"{ano_ingresso_int + ano_de_estudo - 1}.1"
            sem_2_real = f"{ano_ingresso_int + ano_de_estudo - 1}.2"

            evadidos_s1 = grupo[(grupo['status_academico'] == 'Evadido') & (grupo['semestre_egresso'].notna()) & (grupo['semestre_egresso'] <= sem_1_real)].shape[0]
            formados_s1 = grupo[(grupo['status_academico'] == 'Formado') & (grupo['semestre_egresso'].notna()) & (grupo['semestre_egresso'] <= sem_1_real)].shape[0]

            evadidos_s2 = grupo[(grupo['status_academico'] == 'Evadido') & (grupo['semestre_egresso'].notna()) & (grupo['semestre_egresso'] <= sem_2_real)].shape[0]
            formados_s2 = grupo[(grupo['status_academico'] == 'Formado') & (grupo['semestre_egresso'].notna()) & (grupo['semestre_egresso'] <= sem_2_real)].shape[0]

            evasao_perc = [(evadidos_s1 / total_na_coorte) * 100, (evadidos_s2 / total_na_coorte) * 100]
            conclusao_perc = [(formados_s1 / total_na_coorte) * 100, (formados_s2 / total_na_coorte) * 100]
            permanencia_perc = [100 - evasao_perc[0] - conclusao_perc[0], 100 - evasao_perc[1] - conclusao_perc[1]]

            dados_por_ano[ano_ingresso_str][ano_de_estudo] = {
                'semestres_label': [f'Semestre {semestre_impar}', f'Semestre {semestre_par}'],
                'permanencia_perc': permanencia_perc, 'evasao_perc': evasao_perc, 'conclusao_perc': conclusao_perc
            }
            
    # Simplificado: oferece uma lista fixa de anos de estudo para análise
    anos_de_estudo_disponiveis = list(range(1, 6))

    return {
        'dados_por_ano': dados_por_ano,
        'anos_de_estudo_disponiveis': anos_de_estudo_disponiveis
    }

# O resto do ficheiro permanece igual...
def _calcular_e_formatar_resposta_json(subquery: Subquery) -> dict:
    """ Formata a resposta JSON final para o dashboard, incluindo o resumo de risco. """
    
    # Cálculos existentes para os outros gráficos
    dados_cursos = db.session.query(Curso.nome, func.count(subquery.c.id)).join(Turma, Curso.id == Turma.curso_id).join(subquery, Turma.id == subquery.c.turma_id).group_by(Curso.nome).all()
    dados_status = db.session.query(subquery.c.status_academico, func.count(subquery.c.id)).group_by(subquery.c.status_academico).all()
    dados_evasao_curso = db.session.query(Curso.nome, func.count(subquery.c.id)).join(Turma, Curso.id == Turma.curso_id).join(subquery, Turma.id == subquery.c.turma_id).filter(subquery.c.status_academico == 'Evadido').group_by(Curso.nome).all()
    dados_trajetoria = _calcular_e_formatar_dados_trajetoria(subquery)

    # Novo cálculo para o gráfico de risco
    # 1. Obtém os IDs dos alunos filtrados
    aluno_ids_filtrados = [row[0] for row in db.session.query(subquery.c.id).all()]
    
    # 2. Busca os objetos Aluno correspondentes
    alunos_para_analise = Aluno.query.filter(Aluno.id.in_(aluno_ids_filtrados)).all()
    
    # 3. Calcula o risco para cada aluno e conta os níveis
    contagem_risco = {'Alto': 0, 'Médio': 0, 'Baixo': 0}
    for aluno in alunos_para_analise:
        risco_info = calcular_risco_evasao(aluno)
        if risco_info['nivel'] in contagem_risco:
            contagem_risco[risco_info['nivel']] += 1
            
    dados_risco = {
        'labels': list(contagem_risco.keys()),
        'data': list(contagem_risco.values())
    }

    return {
        'cursos_chart': {'labels': [i[0] for i in dados_cursos], 'data': [i[1] for i in dados_cursos]},
        'status_chart': {'labels': [i[0] for i in dados_status], 'data': [i[1] for i in dados_status]},
        'evasao_curso_chart': {'labels': [i[0] for i in dados_evasao_curso], 'data': [i[1] for i in dados_evasao_curso]},
        'trajetoria_coorte_chart': dados_trajetoria,
        # Adiciona os novos dados à resposta da API
        'risco_evasao_chart': dados_risco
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
        traceback.print_exc()
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500