from dotenv import load_dotenv

# Carrega as variáveis do arquivo .flaskenv para o ambiente
# load_dotenv()

from app import create_app, db
from app.models import Aluno, Curso, Turma, Campus
from datetime import date
import random
from faker import Faker

app = create_app()


@app.cli.command("seed-db")
def seed_db():
    """Limpa e popula o banco de dados com a estrutura relacional completa."""
    with app.app_context():
        # ... (o resto do código do seed-db continua o mesmo) ...
        db.session.query(Aluno).delete()
        db.session.query(Turma).delete()
        db.session.query(Curso).delete()
        db.session.query(Campus).delete()
        print("Tabelas limpas.")

        campus_sjc = Campus(nome='Campus Sede - SJC', cidade='São José dos Campos')
        campus_jac = Campus(nome='Campus Vale - Jacareí', cidade='Jacareí')
        db.session.add_all([campus_sjc, campus_jac])
        db.session.commit()
        print("Campus criados.")

        curso_es = Curso(nome='Engenharia de Software', codigo_curso='ES01', modalidade='Presencial', campus=campus_sjc)
        curso_dir = Curso(nome='Direito', codigo_curso='DIR01', modalidade='Presencial', campus=campus_sjc)
        curso_adm = Curso(nome='Administração', codigo_curso='ADM01', modalidade='EAD', campus=campus_jac)
        db.session.add_all([curso_es, curso_dir, curso_adm])
        db.session.commit()
        print("Cursos criados.")

        turma_es_1 = Turma(periodo='2023.1', vagas_ofertadas=50, curso=curso_es)
        turma_dir_1 = Turma(periodo='2023.1', vagas_ofertadas=60, curso=curso_dir)
        turma_adm_1 = Turma(periodo='2024.1', vagas_ofertadas=100, curso=curso_adm)
        db.session.add_all([turma_es_1, turma_dir_1, turma_adm_1])
        db.session.commit()
        print("Turmas criadas.")

        alunos_para_add = [
            Aluno(matricula_id='2023001', nome_completo='Ana Silva', cpf='111.111.111-11',
                  data_ingresso=date(2023, 2, 1), data_nascimento=date(2005, 5, 10), sexo='Feminino', cor_raca='Parda',
                  pcd=False, renda_bruta_familiar=3500.0, escola_origem='Pública', forma_ingresso='Vestibular',
                  status_academico='Ativo', turma=turma_es_1),
            Aluno(matricula_id='2023002', nome_completo='Bruno Costa', cpf='222.222.222-22',
                  data_ingresso=date(2023, 2, 1), data_nascimento=date(2004, 8, 22), sexo='Masculino',
                  cor_raca='Branca', pcd=False, renda_bruta_familiar=8000.0, escola_origem='Particular',
                  forma_ingresso='Vestibular', status_academico='Ativo', turma=turma_dir_1),
            Aluno(matricula_id='2024001', nome_completo='Carlos Dias', cpf='333.333.333-33',
                  data_ingresso=date(2024, 2, 1), data_nascimento=date(2006, 1, 15), sexo='Masculino', cor_raca='Preta',
                  pcd=True, renda_bruta_familiar=2500.0, escola_origem='Pública', forma_ingresso='ENEM/SISU',
                  status_academico='Trancado', turma=turma_adm_1),
            Aluno(matricula_id='2023003', nome_completo='Daniela Faria', status_academico='Evadido', turma=turma_es_1,
                  sexo='Feminino', pcd=False, data_ingresso=date(2023, 2, 1)),
            Aluno(matricula_id='2023004', nome_completo='Eduardo Lima', status_academico='Ativo', turma=turma_es_1,
                  sexo='Masculino', pcd=False, data_ingresso=date(2023, 2, 1)),
            Aluno(matricula_id='2023005', nome_completo='Fernanda Mota', status_academico='Evadido', turma=turma_dir_1,
                  sexo='Feminino', pcd=False, data_ingresso=date(2023, 2, 1), forma_ingresso='Transferência'),
        ]
        db.session.add_all(alunos_para_add)
        db.session.commit()
        print(f"{len(alunos_para_add)} alunos criados.")
        print("Banco de dados populado com sucesso!")


if __name__ == '__main__':
    app.run(debug=True)