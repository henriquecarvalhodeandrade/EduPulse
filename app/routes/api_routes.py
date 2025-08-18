# app/routes/api_routes.py

import time
from flask import Blueprint, jsonify, request
from sqlalchemy import func, extract, Subquery
from .. import db
from ..models import Aluno, Turma, Curso

api_bp = Blueprint('api_bp', __name__, url_prefix='/api')

# --- Funções Auxiliares para a Rota do Dashboard (SRP) ---

def _get_base_query_com_filtros() -> Subquery:
    """
    Constrói e aplica os filtros de request à query base de alunos.
    Retorna a query filtrada como uma subquery para reuso.
    Esta função tem a ÚNICA responsabilidade de FILTRAR os dados.
    """
    query_base = db.session.query(Aluno).join(Turma).join(Curso)

    filtros_mapeados = {
        'curso': (Curso.nome, 'eq'),
        'periodo': (Turma.periodo, 'eq'),
        'sexo': (Aluno.sexo, 'eq'),
        'pcd': (Aluno.pcd, 'bool'),
        'escola': (Aluno.escola_origem, 'eq'),
        'ingresso': (Aluno.forma_ingresso, 'eq'),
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

def _calcular_dados_graficos(subquery: Subquery) -> dict:
    """
    Executa todas as consultas de agregação para os gráficos.
    Esta função tem a ÚNICA responsabilidade de CALCULAR os dados.
    """
    # Gráfico: Total de Alunos por Curso
    dados_cursos = db.session.query(
        Curso.nome, func.count(subquery.c.id)
    ).join(Turma, Curso.id == Turma.curso_id).join(
        subquery, Turma.id == subquery.c.turma_id
    ).group_by(Curso.nome).all()

    # Gráfico: Visão Geral por Status
    dados_status = db.session.query(
        subquery.c.status_academico, func.count(subquery.c.id)
    ).group_by(subquery.c.status_academico).all()

    # Gráfico: Evasão por Curso
    dados_evasao_curso = db.session.query(
        Curso.nome, func.count(subquery.c.id)
    ).join(Turma, Curso.id == Turma.curso_id).join(
        subquery, Turma.id == subquery.c.turma_id
    ).filter(subquery.c.status_academico == 'Evadido').group_by(Curso.nome).all()

    # Gráfico: Evasão por Coorte
    ano_ingresso = extract('year', subquery.c.data_ingresso).label('ano_ingresso')
    dados_evasao_coorte = db.session.query(
        ano_ingresso, func.count(subquery.c.id)
    ).filter(subquery.c.status_academico == 'Evadido').group_by(ano_ingresso).order_by(ano_ingresso).all()

    # Gráfico: Status por Forma de Ingresso
    dados_ingresso_status = db.session.query(
        subquery.c.forma_ingresso,
        subquery.c.status_academico,
        func.count(subquery.c.id)
    ).filter(subquery.c.forma_ingresso.isnot(None)).group_by(
        subquery.c.forma_ingresso, subquery.c.status_academico
    ).all()

    return {
        'dados_cursos': dados_cursos,
        'dados_status': dados_status,
        'dados_evasao_curso': dados_evasao_curso,
        'dados_evasao_coorte': dados_evasao_coorte,
        'dados_ingresso_status': dados_ingresso_status,
    }

def _formatar_resposta_json(dados_calculados: dict) -> dict:
    """
    Formata os dados calculados para o formato JSON esperado pelo front-end.
    Esta função tem a ÚNICA responsabilidade de FORMATAR a saída.
    """
    # Formatação para o gráfico de Status por Ingresso
    dados_ingresso_status = dados_calculados['dados_ingresso_status']
    labels_ingresso = sorted(list(set([i[0] for i in dados_ingresso_status])))
    series_status = sorted(list(set([i[1] for i in dados_ingresso_status])))
    series_formatada = []
    for status in series_status:
        data_points = [
            next((item[2] for item in dados_ingresso_status if item[0] == ingresso and item[1] == status), 0)
            for ingresso in labels_ingresso
        ]
        series_formatada.append({'name': status, 'data': data_points})

    # Montagem do JSON final
    resposta = {
        'cursos_chart': {
            'labels': [i[0] for i in dados_calculados['dados_cursos']],
            'data': [i[1] for i in dados_calculados['dados_cursos']]
        },
        'status_chart': {
            'labels': [i[0] for i in dados_calculados['dados_status']],
            'data': [i[1] for i in dados_calculados['dados_status']]
        },
        'evasao_curso_chart': {
            'labels': [i[0] for i in dados_calculados['dados_evasao_curso']],
            'data': [i[1] for i in dados_calculados['dados_evasao_curso']]
        },
        'evasao_coorte_chart': {
            'labels': [str(int(i[0])) if i[0] is not None else "N/A" for i in dados_calculados['dados_evasao_coorte']],
            'data': [i[1] for i in dados_calculados['dados_evasao_coorte']]
        },
        'ingresso_status_chart': {
            'labels': labels_ingresso,
            'series': series_formatada
        }
    }
    return resposta

# --- Rotas da API ---

@api_bp.route('/opcoes_filtro')
def api_opcoes_filtro():
    """Fornece as opções de valores distintos para os filtros do dashboard."""
    try:
        # Esta rota já é bem focada, então a manteremos como está.
        cursos_db = db.session.query(Curso.nome).distinct().order_by(Curso.nome).all()
        periodos_db = db.session.query(Turma.periodo).distinct().order_by(Turma.periodo.desc()).all()
        sexos_db = db.session.query(Aluno.sexo).distinct().filter(Aluno.sexo.isnot(None)).all()
        escolas_db = db.session.query(Aluno.escola_origem).distinct().filter(Aluno.escola_origem.isnot(None)).all()
        ingressos_db = db.session.query(Aluno.forma_ingresso).distinct().filter(Aluno.forma_ingresso.isnot(None)).all()
        racas_db = db.session.query(Aluno.cor_raca).distinct().filter(Aluno.cor_raca.isnot(None)).all()

        return jsonify({
            'cursos': [item[0] for item in cursos_db],
            'periodos': [item[0] for item in periodos_db],
            'sexos': [item[0] for item in sexos_db],
            'escolas': [item[0] for item in escolas_db],
            'ingressos': [item[0] for item in ingressos_db],
            'racas': [item[0] for item in racas_db]
        })
    except Exception as e:
        print(f"Erro em /api/opcoes_filtro: {e}")
        return jsonify(error=f"Erro ao buscar opções de filtro: {e}"), 500


@api_bp.route('/dados_dashboard')
def api_dados_dashboard():
    """
    Orquestra a busca e formatação dos dados para o dashboard.
    Delega as responsabilidades de filtrar, calcular e formatar para funções auxiliares.
    """
    try:
        # time.sleep(2) # Lembre-se de remover ou comentar em produção

        # 1. Delega a responsabilidade de filtrar
        dados_filtrados_subquery = _get_base_query_com_filtros()
        
        # 2. Delega a responsabilidade de calcular
        dados_calculados = _calcular_dados_graficos(dados_filtrados_subquery)
        
        # 3. Delega a responsabilidade de formatar
        resposta_json = _formatar_resposta_json(dados_calculados)

        return jsonify(resposta_json)

    except Exception as e:
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500
