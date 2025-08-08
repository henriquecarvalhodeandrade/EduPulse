from app import create_app, db
from app.models import Aluno, Curso, Turma

app = create_app()

@app.cli.command("seed-db")
def seed_db():
    """Limpa e popula o banco de dados com a estrutura relacional."""
    with app.app_context():
        db.session.query(Aluno).delete()
        db.session.query(Turma).delete()
        db.session.query(Curso).delete()
        print("Tabelas limpas.")

        curso_es = Curso(nome='Engenharia de Software')
        curso_dir = Curso(nome='Direito')
        curso_med = Curso(nome='Medicina')
        curso_arq = Curso(nome='Arquitetura')
        db.session.add_all([curso_es, curso_dir, curso_med, curso_arq])
        db.session.commit()
        print("Cursos criados.")
        
        turma_es_1 = Turma(periodo='2023.1', curso=curso_es)
        turma_es_2 = Turma(periodo='2023.2', curso=curso_es)
        turma_es_3 = Turma(periodo='2024.1', curso=curso_es)
        turma_dir_1 = Turma(periodo='2023.1', curso=curso_dir)
        turma_dir_2 = Turma(periodo='2024.1', curso=curso_dir)
        turma_med_1 = Turma(periodo='2023.1', curso=curso_med)
        db.session.add_all([turma_es_1, turma_es_2, turma_es_3, turma_dir_1, turma_dir_2, turma_med_1])
        db.session.commit()
        print("Turmas criadas.")
        
        alunos_para_add = [
            Aluno(matricula_id='20250000', nome_completo='Ana Silva', status='Matriculado', turma=turma_es_1, genero='Feminino', pcd=False),
            Aluno(matricula_id='20250001', nome_completo='Bruno Costa', status='Matriculado', turma=turma_dir_1, genero='Masculino', pcd=False),
            Aluno(matricula_id='20250002', nome_completo='Carlos Dias', status='Matriculado', turma=turma_med_1, genero='Masculino', pcd=True),
            Aluno(matricula_id='20250003', nome_completo='Daniela Faria', status='Trancado', turma=turma_es_3, genero='Feminino', pcd=False),
            Aluno(matricula_id='20250004', nome_completo='Eduardo Lima', status='Matriculado', turma=turma_es_2, genero='Masculino', pcd=False),
            Aluno(matricula_id='20250005', nome_completo='Fernanda Mota', status='Transferido', turma=turma_dir_2, genero='Feminino', pcd=False),
        ]
        db.session.add_all(alunos_para_add)
        db.session.commit()
        print(f"{len(alunos_para_add)} alunos criados.")
        print("Banco de dados populado com sucesso!")


if __name__ == '__main__':
    app.run(debug=True)