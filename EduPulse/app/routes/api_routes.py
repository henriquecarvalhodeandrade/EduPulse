from flask import Blueprint, jsonify, request
from sqlalchemy import func
from .. import db
from ..models import Aluno, Turma, Curso

api_bp = Blueprint('api_bp', __name__, url_prefix='/api')

@api_bp.route('/opcoes_filtro')
def api_opcoes_filtro():
    try:
        cursos_db = db.session.query(Curso.nome).distinct().order_by(Curso.nome).all()
        periodos_db = db.session.query(Turma.periodo).distinct().order_by(Turma.periodo.desc()).all()
        generos_db = db.session.query(Aluno.genero).distinct().filter(Aluno.genero.isnot(None)).all()
        cursos = [item[0] for item in cursos_db]
        periodos = [item[0] for item in periodos_db]
        generos = [item[0] for item in generos_db]
        return jsonify({'cursos': cursos, 'periodos': periodos, 'generos': generos})
    except Exception as e:
        return jsonify(error=f"Erro ao buscar opções de filtro: {e}"), 500

@api_bp.route('/dados_dashboard')
def api_dados_dashboard():
    try:
        filtro_curso = request.args.get('curso')
        filtro_periodo = request.args.get('periodo')
        filtro_genero = request.args.get('genero')
        filtro_pcd = request.args.get('pcd')

        # CORREÇÃO: Usamos .select_from() para dizer ao SQLAlchemy para começar pela tabela Aluno.
        query_status = db.session.query(Aluno.status, func.count(Aluno.id))\
            .select_from(Aluno).join(Turma).join(Curso)
        
        # CORREÇÃO: Usamos .select_from() para dizer ao SQLAlchemy para começar pela tabela Curso.
        query_cursos = db.session.query(Curso.nome, func.count(Aluno.id))\
            .select_from(Curso).join(Turma).join(Aluno)

        # Aplicando os filtros (lógica inalterada, já estava correta)
        if filtro_curso:
            query_status = query_status.filter(Curso.nome == filtro_curso)
            query_cursos = query_cursos.filter(Curso.nome == filtro_curso)
        if filtro_periodo:
            query_status = query_status.filter(Turma.periodo == filtro_periodo)
            query_cursos = query_cursos.filter(Turma.periodo == filtro_periodo)
        if filtro_genero:
            query_status = query_status.filter(Aluno.genero == filtro_genero)
            query_cursos = query_cursos.filter(Aluno.genero == filtro_genero)
        if filtro_pcd:
            is_pcd = filtro_pcd.lower() == 'true'
            query_status = query_status.filter(Aluno.pcd == is_pcd)
            query_cursos = query_cursos.filter(Aluno.pcd == is_pcd)

        # Executando as queries
        dados_db_status = query_status.group_by(Aluno.status).all()
        dados_db_cursos = query_cursos.group_by(Curso.nome).all()
        
        # Formatação dos dados (lógica inalterada)
        dados_grafico_status = {'labels': [i[0] for i in dados_db_status], 'data': [i[1] for i in dados_db_status]}
        dados_grafico_cursos = {'labels': [i[0] for i in dados_db_cursos], 'data': [i[1] for i in dados_db_cursos]}
        return jsonify({'status_chart': dados_grafico_status, 'cursos_chart': dados_grafico_cursos})
    except Exception as e:
        # Imprime o erro no terminal para depuração
        print(f"!!!!!! ERRO NA ROTA /dados_dashboard: {e}")
        return jsonify(error="Erro interno ao buscar dados do dashboard"), 500