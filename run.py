# run.py
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .flaskenv para o ambiente
load_dotenv()

from app import create_app, db
from app.models import Aluno, Curso, Turma, Campus

app = create_app()

@app.cli.command("seed-db")
def seed_db():
    """Limpa e popula o banco de dados com a estrutura completa de cursos e turmas."""
    with app.app_context():
        print("Iniciando o processo de seed...")
        
        db.session.query(Aluno).delete()
        db.session.query(Turma).delete()
        db.session.query(Curso).delete()
        db.session.query(Campus).delete()
        print("Tabelas limpas.")

        campus_sjc = Campus(nome='Campus Sede - SJC', cidade='São José dos Campos')
        db.session.add(campus_sjc)
        db.session.commit()
        print("Campus criado.")

        # MUDANÇA: Adicionados os novos cursos do ficheiro CSV
        cursos_para_add = [
            Curso(nome='Engenharia de Software', codigo_curso='ES01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Direito', codigo_curso='DIR01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Administração', codigo_curso='ADM01', modalidade='EAD', campus=campus_sjc),
            Curso(nome='Engenharia Civil', codigo_curso='EC01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Arquitetura e Urbanismo', codigo_curso='ARQ01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Ciência da Computação', codigo_curso='CC01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Medicina', codigo_curso='MED01', modalidade='Presencial', campus=campus_sjc)
        ]
        db.session.add_all(cursos_para_add)
        db.session.commit()
        print(f"{len(cursos_para_add)} cursos criados.")

        # MUDANÇA: Adicionado o ano de 2025 e diferentes turnos
        turmas_para_add = []
        anos = ['2021', '2022', '2023', '2024', '2025']
        turnos = ['Matutino', 'Vespertino', 'Noturno', 'Integral']
        
        cursos_db = Curso.query.all()

        for curso in cursos_db:
            for ano in anos:
                for turno in turnos:
                     turmas_para_add.append(
                         Turma(periodo=f'{ano}.1', vagas_ofertadas=50, curso=curso, turno=turno)
                     )

        db.session.add_all(turmas_para_add)
        db.session.commit()
        print(f"{len(turmas_para_add)} turmas criadas.")
        
        print("Banco de dados populado com sucesso! Agora você pode importar o ficheiro 'alunos_geral.csv'.")

