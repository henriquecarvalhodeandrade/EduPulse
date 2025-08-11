from app import create_app, db
from app.models import Aluno, Curso, Turma, Campus
from datetime import date
import random
from faker import Faker

app = create_app()

@app.cli.command("seed-db")
def seed_db():
    """Limpa e popula o banco de dados com uma grande quantidade de dados de teste realistas."""
    
    with app.app_context():
        # Limpa as tabelas na ordem correta
        print("Limpando tabelas...")
        db.session.query(Aluno).delete()
        db.session.query(Turma).delete()
        db.session.query(Curso).delete()
        db.session.query(Campus).delete()
        print("Tabelas limpas.")

        # Inicializa o Faker para gerar dados em português do Brasil
        fake = Faker('pt_BR')

        # 1. Cria os Campus
        campus_sjc = Campus(nome='Campus Sede - SJC', cidade='São José dos Campos')
        campus_jac = Campus(nome='Campus Vale - Jacareí', cidade='Jacareí')
        campus_list = [campus_sjc, campus_jac]
        db.session.add_all(campus_list)
        db.session.commit()
        print(f"{len(campus_list)} Campus criados.")

        # 2. Cria os Cursos
        nomes_cursos = [
            'Engenharia de Software', 'Direito', 'Medicina', 'Arquitetura e Urbanismo', 
            'Administração', 'Psicologia', 'Ciência da Computação'
        ]
        cursos_criados = []
        for nome in random.sample(nomes_cursos, 5): # Seleciona 5 cursos aleatórios da lista
            curso = Curso(
                nome=nome,
                codigo_curso=f"{nome[:3].upper()}{random.randint(1,99):02d}",
                modalidade=random.choice(['Presencial', 'EAD']),
                campus=random.choice(campus_list)
            )
            cursos_criados.append(curso)
        db.session.add_all(cursos_criados)
        db.session.commit()
        print(f"{len(cursos_criados)} Cursos criados.")
        
        # 3. Cria as Turmas
        periodos = ['2023.1', '2023.2', '2024.1', '2024.2', '2025.1']
        turmas_criadas = []
        for curso in cursos_criados:
            for _ in range(random.randint(2, 4)): # Cria de 2 a 4 turmas por curso
                turma = Turma(
                    periodo=random.choice(periodos),
                    vagas_ofertadas=random.randint(40, 100),
                    curso=curso
                )
                turmas_criadas.append(turma)
        db.session.add_all(turmas_criadas)
        db.session.commit()
        print(f"{len(turmas_criadas)} Turmas criadas.")
        
        # 4. Cria os Alunos (30 por curso)
        alunos_criados = []
        status_opcoes = ['Ativo', 'Ativo', 'Ativo', 'Ativo', 'Trancado', 'Evadido']
        escola_opcoes = ['Pública', 'Pública', 'Particular']
        ingresso_opcoes = ['Vestibular', 'Vestibular', 'ENEM/SISU', 'Transferência']
        raca_opcoes = ['Branca', 'Parda', 'Parda', 'Preta', 'Amarela', 'Indígena']

        matricula_counter = 20250000
        for curso in cursos_criados:
            turmas_do_curso = [t for t in turmas_criadas if t.curso_id == curso.id]
            if not turmas_do_curso:
                continue

            for i in range(30):
                sexo = random.choice(['Masculino', 'Feminino'])
                nome = fake.name_male() if sexo == 'Masculino' else fake.name_female()
                
                aluno = Aluno(
                    matricula_id=str(matricula_counter),
                    nome_completo=nome,
                    cpf=fake.cpf(),
                    data_ingresso=fake.date_between(start_date='-2y', end_date='today'),
                    data_nascimento=fake.date_of_birth(minimum_age=17, maximum_age=40),
                    sexo=sexo,
                    cor_raca=random.choice(raca_opcoes),
                    pcd=random.choices([True, False], weights=[5, 95], k=1)[0],
                    renda_bruta_familiar=round(random.uniform(1500, 20000), 2),
                    escola_origem=random.choice(escola_opcoes),
                    forma_ingresso=random.choice(ingresso_opcoes),
                    cidade_origem=fake.city(),
                    estado_origem=fake.state_abbr(),
                    status_academico=random.choice(status_opcoes),
                    turma=random.choice(turmas_do_curso)
                )
                alunos_criados.append(aluno)
                matricula_counter += 1

        db.session.add_all(alunos_criados)
        db.session.commit()
        print(f"{len(alunos_criados)} Alunos criados.")
        print("\nBanco de dados populado com sucesso com dados realistas!")

if __name__ == '__main__':
    app.run(debug=True)