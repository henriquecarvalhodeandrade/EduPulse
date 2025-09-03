# app/routes/api_routes.py

from flask import Blueprint, jsonify, request
from sqlalchemy import func, Subquery, select
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso

# Cria um Blueprint para agrupar as rotas da API.
# Todas as rotas aqui terão prefixo "/api".
api_bp = Blueprint('api_bp', __name__, url_prefix='/api')


def _get_base_query_com_filtros() -> Subquery:
    """
    Retorna uma subquery de alunos já com filtros aplicados conforme parâmetros da requisição.
    Os filtros podem ser: curso, período, sexo, pcd, escola, ingresso e raça.
    """
    query_base = db.session.query(Aluno).join(Turma).join(Curso)

    # Mapeamento dos filtros disponíveis na API para campos no banco
    filtros_mapeados = {
        'curso': (Curso.nome, 'eq'),
        'periodo': (Turma.periodo, 'eq'),
        'sexo': (Aluno.sexo, 'eq'),
        'pcd': (Aluno.pcd, 'bool'),
        'escola': (Aluno.escola_origem, 'eq'),
        'ingresso': (Aluno.forma_ingresso, 'eq'),
        'raca': (Aluno.cor_raca, 'eq'),
    }

    # Para cada filtro, se ele existir na query string, aplica ao SQLAlchemy
    for nome_filtro, (campo_modelo, tipo_operacao) in filtros_mapeados.items():
        valor = request.args.get(nome_filtro)
        if valor:
            if tipo_operacao == 'bool':
                # Converte "true/false" para booleano
                query_base = query_base.filter(campo_modelo == (valor.lower() == 'true'))
            elif tipo_operacao == 'eq':
                query_base = query_base.filter(campo_modelo == valor)

    # Retorna como subquery (pode ser usada em outras consultas)
    return query_base.subquery()


def _calcular_e_formatar_dados_trajetoria(subquery: Subquery) -> dict:
    """
    Calcula e organiza os dados para o gráfico de trajetória das coortes de alunos.
    Mostra percentuais de permanência, evasão e conclusão ao longo dos anos.
    """

    # Consulta com SQLAlchemy para pegar os campos relevantes
    stmt = select(
        subquery.c.data_ingresso,
        subquery.c.data_egresso,
        subquery.c.status_academico
    )
    result_proxy = db.session.execute(stmt)

    # Cria DataFrame pandas a partir do resultado
    column_names = result_proxy.keys()
    alunos_df = pd.DataFrame(result_proxy.fetchall(), columns=column_names)

    # Caso não haja dados válidos, retorna vazio
    if alunos_df.empty or 'data_ingresso' not in alunos_df or alunos_df['data_ingresso'].isnull().all():
        return {}

    # Converte datas e cria colunas auxiliares
    alunos_df['data_ingresso'] = pd.to_datetime(alunos_df['data_ingresso'])
    alunos_df['data_egresso'] = pd.to_datetime(alunos_df['data_egresso'], errors='coerce')
    alunos_df['ano_ingresso'] = alunos_df['data_ingresso'].dt.year
    alunos_df['duracao_anos'] = (alunos_df['data_egresso'] - alunos_df['data_ingresso']).dt.days / 365.25

    coortes = {}
    # Agrupa alunos pelo ano de ingresso (coorte)
    for ano, grupo in alunos_df.groupby('ano_ingresso'):
        total_na_coorte = len(grupo)
        if total_na_coorte == 0:
            continue

        anos_desde_ingresso = list(range(8))  # até 8 anos após ingresso
        evadidos_acumulados, formados_acumulados = [], []

        # Calcula evolução ano a ano
        for ano_analise in anos_desde_ingresso:
            evadidos = grupo[(grupo['status_academico'] == 'Evadido') & (grupo['duracao_anos'] <= ano_analise)].shape[0]
            formados = grupo[(grupo['status_academico'] == 'Formado') & (grupo['duracao_anos'] <= ano_analise)].shape[0]

            evadidos_acumulados.append((evadidos / total_na_coorte) * 100)
            formados_acumulados.append((formados / total_na_coorte) * 100)

        # Permanência é o que sobra após evasão e conclusão
        permanencia = [100 - e - f for e, f in zip(evadidos_acumulados, formados_acumulados)]

        coortes[int(ano)] = {
            'anos': anos_desde_ingresso,
            'permanencia_perc': permanencia,
            'evasao_perc': evadidos_acumulados,
            'conclusao_perc': formados_acumulados
        }
    return coortes


def _calcular_e_formatar_resposta_json(subquery: Subquery) -> dict:
    """
    Monta a resposta final do dashboard em formato JSON.
    Inclui gráficos por curso, status acadêmico, evasão por curso e trajetória das coortes.
    """

    # Distribuição de alunos por curso
    dados_cursos = (
        db.session.query(Curso.nome, func.count(subquery.c.id))
        .join(Turma, Curso.id == Turma.curso_id)
        .join(subquery, Turma.id == subquery.c.turma_id)
        .group_by(Curso.nome)
        .all()
    )

    # Distribuição de alunos por status (ativo, evadido, formado, etc.)
    dados_status = (
        db.session.query(subquery.c.status_academico, func.count(subquery.c.id))
        .group_by(subquery.c.status_academico)
        .all()
    )

    # Número de evadidos por curso
    dados_evasao_curso = (
        db.session.query(Curso.nome, func.count(subquery.c.id))
        .join(Turma, Curso.id == Turma.curso_id)
        .join(subquery, Turma.id == subquery.c.turma_id)
        .filter(subquery.c.status_academico == 'Evadido')
        .group_by(Curso.nome)
        .all()
    )

    # Gráfico de trajetória (coortes)
    dados_trajetoria = _calcular_e_formatar_dados_trajetoria(subquery)

    return {
        'cursos_chart': {'labels': [i[0] for i in dados_cursos], 'data': [i[1] for i in dados_cursos]},
        'status_chart': {'labels': [i[0] for i in dados_status], 'data': [i[1] for i in dados_status]},
        'evasao_curso_chart': {'labels': [i[0] for i in dados_evasao_curso], 'data': [i[1] for i in dados_evasao_curso]},
        'trajetoria_coorte_chart': dados_trajetoria
    }


@api_bp.route('/opcoes_filtro')
def api_opcoes_filtro():
    """
    Rota que retorna as opções possíveis para filtros do dashboard.
    Exemplo: cursos, períodos, sexos, escolas de origem, formas de ingresso e raças.
    """
    try:
        query = db.session.query(Aluno).join(Turma).join(Curso)

        # Se usuário filtrou por curso, aplica restrição
        curso_selecionado = request.args.get('curso')
        if curso_selecionado:
            query = query.filter(Curso.nome == curso_selecionado)

        # Busca valores únicos de cada campo
        periodos_db = query.with_entities(Turma.periodo).distinct().order_by(Turma.periodo.desc()).all()
        sexos_db = query.with_entities(Aluno.sexo).distinct().filter(Aluno.sexo.isnot(None)).all()
        escolas_db = query.with_entities(Aluno.escola_origem).distinct().filter(Aluno.escola_origem.isnot(None)).all()
        ingressos_db = query.with_entities(Aluno.forma_ingresso).distinct().filter(Aluno.forma_ingresso.isnot(None)).all()
        racas_db = query.with_entities(Aluno.cor_raca).distinct().filter(Aluno.cor_raca.isnot(None)).all()

        # Lista de cursos só é retornada se não houver filtro já aplicado
        cursos = []
        if not curso_selecionado:
            cursos_db = db.session.query(Curso.nome).distinct().order_by(Curso.nome).all()
            cursos = [item[0] for item in cursos_db]

        return jsonify({
            'cursos': cursos,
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
    Rota principal do dashboard.
    Retorna os dados já processados para alimentar os gráficos e estatísticas.
    """
    try:
        dados_filtrados_subquery = _get_base_query_com_filtros()
        resposta_json = _calcular_e_formatar_resposta_json(dados_filtrados_subquery)
        return jsonify(resposta_json)
    except Exception as e:
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500
