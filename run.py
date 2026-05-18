# run.py
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .flaskenv para o ambiente
load_dotenv()

from app import create_app, db
from app.models import Aluno, Curso, Turma, Campus

app = create_app()

@app.cli.command("seed-db")
def seed_db():
    """Limpa e popula o banco de dados com a estrutura de cursos e turmas da faculdade."""
    with app.app_context():
        print("Iniciando o processo de seed...")
        
        # Limpa as tabelas na ordem correta para evitar erros de chave estrangeira
        db.session.query(Aluno).delete()
        db.session.query(Turma).delete()
        db.session.query(Curso).delete()
        db.session.query(Campus).delete()
        print("Tabelas limpas.")

        campus_sjc = Campus(nome='Campus Principal', cidade='Sua Cidade')
        db.session.add(campus_sjc)
        db.session.commit()
        print("Campus criado.")

        # --- MUDANÇA: Adicionados os cursos específicos da sua faculdade ---
        cursos_para_add = [
            Curso(nome='Análise e Desenvolvimento de Sistemas', codigo_curso='ADS01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Pedagogia', codigo_curso='PED01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Arquitetura e Urbanismo', codigo_curso='ARQ01', modalidade='Presencial', campus=campus_sjc),
            Curso(nome='Design de Interiores', codigo_curso='DES01', modalidade='Presencial', campus=campus_sjc)
        ]
        db.session.add_all(cursos_para_add)
        db.session.commit()
        print(f"{len(cursos_para_add)} cursos criados.")

        # Cria turmas para um período de anos realista
        turmas_para_add = []
        anos = ['2020', '2021', '2022', '2023', '2024', '2025']
        turnos = ['Matutino', 'Vespertino', 'Noturno']
        
        cursos_db = Curso.query.all()

        for curso in cursos_db:
            for ano in anos:
                # Adiciona turmas de 1º e 2º semestre para cada ano
                turmas_para_add.append(
                    Turma(periodo=f'{ano}.1', vagas_ofertadas=40, curso=curso, turno='Noturno')
                )
                turmas_para_add.append(
                    Turma(periodo=f'{ano}.2', vagas_ofertadas=40, curso=curso, turno='Noturno')
                )

        db.session.add_all(turmas_para_add)
        db.session.commit()
        print(f"{len(turmas_para_add)} turmas criadas.")
        
        print("Banco de dados populado com sucesso! Agora você pode importar o ficheiro CSV dos alunos.")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)