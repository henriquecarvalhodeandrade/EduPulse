
from .. import db  # Use '..' para subir da pasta 'routes' para a pasta 'app'
from ..models import Aluno, Turma, Curso # Use '..' aqui também para encontrar o models.py
from datetime import datetime


def processar_importacao_alunos(dataframe):
    """
    Processa um DataFrame de alunos para adicionar ou atualizar no banco de dados.
    Retorna o número de alunos adicionados e atualizados.
    """
    alunos_adicionados = 0
    alunos_atualizados = 0

    try:
        for index, row in dataframe.iterrows():
            curso = Curso.query.filter_by(codigo_curso=row['curso_codigo']).first()
            if not curso:
                continue

            turma = Turma.query.filter_by(periodo=row['turma_periodo'], curso_id=curso.id).first()
            if not turma:
                continue

            aluno = Aluno.query.filter_by(matricula_id=row['matricula_id']).first()

            if aluno:  # Atualiza o aluno existente
                aluno.nome_completo = row.get('nome_completo', aluno.nome_completo)
                aluno.status_academico = row.get('status_academico', aluno.status_academico)

                # Atualizando outros campos se existirem no CSV
                if row.get('renda_bruta_familiar') is not None:
                    aluno.renda_bruta_familiar = float(row.get('renda_bruta_familiar') or 0.0)

                # Adicione outras lógicas de atualização aqui...

                alunos_atualizados += 1
            else:  # Cria um novo aluno
                novo_aluno = Aluno(
                    matricula_id=row.get('matricula_id'),
                    nome_completo=row.get('nome_completo'),
                    turma_id=turma.id,
                    cpf=row.get('cpf'),
                    data_ingresso=datetime.strptime(row['data_ingresso'], '%Y-%m-%d').date() if row.get(
                        'data_ingresso') else None,
                    data_nascimento=datetime.strptime(row['data_nascimento'], '%Y-%m-%d').date() if row.get(
                        'data_nascimento') else None,
                    sexo=row.get('sexo'),
                    cor_raca=row.get('cor_raca'),
                    pcd=bool(row.get('pcd')),
                    renda_bruta_familiar=float(row.get('renda_bruta_familiar') or 0.0),
                    escola_origem=row.get('escola_origem'),
                    forma_ingresso=row.get('forma_ingresso'),
                    status_academico=row.get('status_academico', 'Ativo')
                )
                db.session.add(novo_aluno)
                alunos_adicionados += 1

        db.session.commit()

    except Exception as e:
        db.session.rollback()
        # Lança a exceção para ser tratada na rota
        raise e

    return alunos_adicionados, alunos_atualizados