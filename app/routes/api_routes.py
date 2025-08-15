from flask import Blueprint, jsonify, request
from sqlalchemy import func, extract
from .. import db
from ..models import Aluno, Turma, Curso

api_bp = Blueprint('api_bp', __name__, url_prefix='/api')


@api_bp.route('/opcoes_filtro')
def api_opcoes_filtro():
    try:
        cursos_db = db.session.query(Curso.nome).distinct().order_by(Curso.nome).all()
        periodos_db = db.session.query(Turma.periodo).distinct().order_by(Turma.periodo.desc()).all()
        # CORREÇÃO: Usando a coluna 'sexo' do modelo Aluno
        sexos_db = db.session.query(Aluno.sexo).distinct().filter(Aluno.sexo.isnot(None)).all()
        escolas_db = db.session.query(Aluno.escola_origem).distinct().filter(Aluno.escola_origem.isnot(None)).all()
        ingressos_db = db.session.query(Aluno.forma_ingresso).distinct().filter(Aluno.forma_ingresso.isnot(None)).all()
        racas_db = db.session.query(Aluno.cor_raca).distinct().filter(Aluno.cor_raca.isnot(None)).all()

        cursos = [item[0] for item in cursos_db]
        periodos = [item[0] for item in periodos_db]
        sexos = [item[0] for item in sexos_db]
        escolas = [item[0] for item in escolas_db]
        ingressos = [item[0] for item in ingressos_db]
        racas = [item[0] for item in racas_db]

        # CORREÇÃO: Padronizando a chave para 'sexos' para corresponder ao JavaScript
        return jsonify({
            'cursos': cursos,
            'periodos': periodos,
            'sexos': sexos,
            'escolas': escolas,
            'ingressos': ingressos,
            'racas': racas
        })
    except Exception as e:
        print(f"Erro em /api/opcoes_filtro: {e}")
        return jsonify(error=f"Erro ao buscar opções de filtro: {e}"), 500


@api_bp.route('/dados_dashboard')
def api_dados_dashboard():
    try:
        query_base = db.session.query(Aluno).join(Turma).join(Curso)

        # Lendo todos os filtros possíveis da URL
        if request.args.get('curso'):
            query_base = query_base.filter(Curso.nome == request.args.get('curso'))
        if request.args.get('periodo'):
            query_base = query_base.filter(Turma.periodo == request.args.get('periodo'))
        if request.args.get('sexo'):
            query_base = query_base.filter(Aluno.sexo == request.args.get('sexo'))
        if request.args.get('pcd'):
            query_base = query_base.filter(Aluno.pcd == (request.args.get('pcd').lower() == 'true'))
        if request.args.get('escola'):
            query_base = query_base.filter(Aluno.escola_origem == request.args.get('escola'))
        if request.args.get('ingresso'):
            query_base = query_base.filter(Aluno.forma_ingresso == request.args.get('ingresso'))
        if request.args.get('raca'):
            query_base = query_base.filter(Aluno.cor_raca == request.args.get('raca'))

        dados_filtrados_subquery = query_base.subquery()

        # --- CÁLCULOS PARA OS GRÁFICOS (agora usando as colunas corretas) ---

        dados_db_cursos = db.session.query(Curso.nome, func.count(dados_filtrados_subquery.c.id)).join(Turma,
                                                                                                       Curso.id == Turma.curso_id).join(
            dados_filtrados_subquery, Turma.id == dados_filtrados_subquery.c.turma_id).group_by(Curso.nome).all()
        # CORREÇÃO: Usando a coluna 'status_academico'
        dados_db_status = db.session.query(dados_filtrados_subquery.c.status_academico,
                                           func.count(dados_filtrados_subquery.c.id)).group_by(
            dados_filtrados_subquery.c.status_academico).all()
        # CORREÇÃO: Usando a coluna 'status_academico'
        dados_db_evasao_curso = db.session.query(Curso.nome, func.count(dados_filtrados_subquery.c.id)).join(Turma,
                                                                                                             Curso.id == Turma.curso_id).join(
            dados_filtrados_subquery, Turma.id == dados_filtrados_subquery.c.turma_id).filter(
            dados_filtrados_subquery.c.status_academico == 'Evadido').group_by(Curso.nome).all()
        # CORREÇÃO: Usando a coluna 'status_academico'
        dados_db_evasao_ingresso = db.session.query(dados_filtrados_subquery.c.forma_ingresso,
                                                    func.count(dados_filtrados_subquery.c.id)).filter(
            dados_filtrados_subquery.c.status_academico == 'Evadido').group_by(
            dados_filtrados_subquery.c.forma_ingresso).all()

        # CORREÇÃO: Consulta para Evasão por Coorte mais robusta e usando a coluna correta
        ano_ingresso = extract('year', dados_filtrados_subquery.c.data_ingresso).label('ano_ingresso')
        dados_db_evasao_coorte = db.session.query(
            ano_ingresso,
            func.count(dados_filtrados_subquery.c.id)
        ).filter(dados_filtrados_subquery.c.status_academico == 'Evadido') \
            .group_by(ano_ingresso).order_by(ano_ingresso).all()

        resposta_json = {
            'cursos_chart': {'labels': [i[0] for i in dados_db_cursos], 'data': [i[1] for i in dados_db_cursos]},
            'status_chart': {'labels': [i[0] for i in dados_db_status], 'data': [i[1] for i in dados_db_status]},
            'evasao_curso_chart': {'labels': [i[0] for i in dados_db_evasao_curso],
                                   'data': [i[1] for i in dados_db_evasao_curso]},
            'evasao_ingresso_chart': {'labels': [i[0] for i in dados_db_evasao_ingresso],
                                      'data': [i[1] for i in dados_db_evasao_ingresso]},
            'evasao_coorte_chart': {
                'labels': [str(int(i[0])) if i[0] is not None else "N/A" for i in dados_db_evasao_coorte],
                'data': [i[1] for i in dados_db_evasao_coorte]}
        }

        return jsonify(resposta_json)
    except Exception as e:
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500