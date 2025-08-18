from flask import Blueprint, jsonify, request
from sqlalchemy import func, extract
from .. import db
from ..models import Aluno, Turma, Curso
import time
from flask import Blueprint, jsonify, request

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
        time.sleep(2)
        query_base = db.session.query(Aluno).join(Turma).join(Curso)

        # Mapeamento de filtros: Aberto para extensão!
        # Para adicionar um novo filtro, basta adicionar uma linha aqui.
        filtros_mapeados = {
            'curso': (Curso.nome, 'eq'),
            'periodo': (Turma.periodo, 'eq'),
            'sexo': (Aluno.sexo, 'eq'),
            'pcd': (Aluno.pcd, 'bool'),
            'escola': (Aluno.escola_origem, 'eq'),
            'ingresso': (Aluno.forma_ingresso, 'eq'),
            'raca': (Aluno.cor_raca, 'eq'),
        }

        # Lógica de filtro fechada para modificação!
        # Este loop funciona para qualquer filtro adicionado no mapeamento acima.
        for nome_filtro, (campo_modelo, tipo_operacao) in filtros_mapeados.items():
            valor = request.args.get(nome_filtro)
            if valor: # Aplica o filtro se o valor não for nulo/vazio
                if tipo_operacao == 'bool':
                    query_base = query_base.filter(campo_modelo == (valor.lower() == 'true'))
                elif tipo_operacao == 'eq':
                    query_base = query_base.filter(campo_modelo == valor)
                # No futuro, você pode adicionar outros tipos de operação, como 'like', 'gt', etc.

        # --- O RESTO DA FUNÇÃO CONTINUA EXATAMENTE IGUAL ---
        dados_filtrados_subquery = query_base.subquery()

        # ... (todo o resto do seu código de agregação e retorno do JSON)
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
        
            # Adicione este bloco antes do 'resposta_json'

        # --- CÁLCULO PARA O NOVO GRÁFICO: STATUS POR FORMA DE INGRESSO ---
        dados_db_ingresso_status = db.session.query(
            dados_filtrados_subquery.c.forma_ingresso,
            dados_filtrados_subquery.c.status_academico,
            func.count(dados_filtrados_subquery.c.id)
        ).filter(dados_filtrados_subquery.c.forma_ingresso.isnot(None)) \
        .group_by(dados_filtrados_subquery.c.forma_ingresso, dados_filtrados_subquery.c.status_academico).all()

        # Transformação dos dados para o formato do Plotly (barras agrupadas)
        labels_ingresso = sorted(list(set([i[0] for i in dados_db_ingresso_status])))
        series_status = sorted(list(set([i[1] for i in dados_db_ingresso_status])))

        dados_grafico_ingresso_status = {
            'labels': labels_ingresso,
            'series': []
        }

        for status in series_status:
            data_points = []
            for ingresso in labels_ingresso:
                # Encontra o valor correspondente ou usa 0 se não existir
                valor = next((item[2] for item in dados_db_ingresso_status if item[0] == ingresso and item[1] == status), 0)
                data_points.append(valor)
            dados_grafico_ingresso_status['series'].append({'name': status, 'data': data_points})

        # Modifique o resposta_json para incluir o novo gráfico
        resposta_json = {
            'cursos_chart': {'labels': [i[0] for i in dados_db_cursos], 'data': [i[1] for i in dados_db_cursos]},
            'status_chart': {'labels': [i[0] for i in dados_db_status], 'data': [i[1] for i in dados_db_status]},
            'evasao_curso_chart': {'labels': [i[0] for i in dados_db_evasao_curso],
                                'data': [i[1] for i in dados_db_evasao_curso]},
            'evasao_ingresso_chart': {'labels': [i[0] for i in dados_db_evasao_ingresso],
                                    'data': [i[1] for i in dados_db_evasao_ingresso]},
            'evasao_coorte_chart': {
                'labels': [str(int(i[0])) if i[0] is not None else "N/A" for i in dados_db_evasao_coorte],
                'data': [i[1] for i in dados_db_evasao_coorte]},
            # ADICIONE A LINHA ABAIXO
            'ingresso_status_chart': dados_grafico_ingresso_status
        }

        return jsonify(resposta_json)

    except Exception as e:
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500