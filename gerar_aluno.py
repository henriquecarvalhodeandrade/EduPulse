import csv
import random
from datetime import date, timedelta

# Listas de dados expandidas para geração
nomes_masculinos = ['Miguel', 'Arthur', 'Heitor', 'Bernardo', 'Noah', 'Davi', 'Théo', 'Lorenzo', 'Gabriel', 'Enzo', 'Pedro', 'Samuel', 'João', 'Lucas', 'Benjamin']
nomes_femininos = ['Helena', 'Alice', 'Laura', 'Valentina', 'Sophia', 'Isabela', 'Manuela', 'Júlia', 'Lívia', 'Maria', 'Cecília', 'Beatriz', 'Eloá', 'Heloísa', 'Maria Eduarda']
sobrenomes = ['Silva', 'Santos', 'Oliveira', 'Souza', 'Pereira', 'Lima', 'Carvalho', 'Rodrigues', 'Almeida', 'Costa', 'Gomes', 'Martins', 'Melo', 'Barbosa', 'Ribeiro', 'Nascimento', 'Ferreira', 'Cardoso', 'Pires', 'Lopes']
cursos = {
    'ES01': 'Engenharia de Software',
    'DIR01': 'Direito',
    'ADM01': 'Administração',
    'MED01': 'Medicina',
    'ARQ01': 'Arquitetura',
    'EC01': 'Engenharia Civil',
    'PSI01': 'Psicologia',
    'CC01': 'Ciência da Computação',
    'FIS01': 'Física',
    'QUI01': 'Química',
    'BIO01': 'Biologia'
}
turnos = ['Noturno', 'Matutino', 'Integral', 'Vespertino']
status_academico = ['Formado', 'Ativo', 'Evadido', 'Trancado']
estados_civis = ['Solteiro(a)', 'Casado(a)', 'Divorciado(a)']
cores_raca = ['Branca', 'Preta', 'Parda', 'Amarela', 'Indígena']
escolas_origem = ['Pública', 'Particular']
formas_ingresso = ['Vestibular', 'ENEM/SISU', 'Transferência', 'Rematrícula', 'Reingresso']

def gerar_data_aleatoria(start_date, end_date):
    """Gera uma data aleatória entre duas datas."""
    delta = end_date - start_date
    int_delta = (delta.days * 24 * 60 * 60) + (delta.seconds)
    random_second = random.randrange(int_delta)
    return start_date + timedelta(seconds=random_second)

def gerar_aluno(matricula_id, turma_periodo, data_ingresso_base):
    """Gera um dicionário com os dados de um aluno."""
    # Gênero e nome
    genero_sexo = random.choice(['Masculino', 'Feminino'])
    if genero_sexo == 'Masculino':
        nome = random.choice(nomes_masculinos)
    else:
        nome = random.choice(nomes_femininos)
    sobrenome_completo = ' '.join(random.sample(sobrenomes, 2))
    nome_completo = f"{nome} {sobrenome_completo}"

    # Dados aleatórios
    curso_codigo = random.choice(list(cursos.keys()))
    turno = random.choice(turnos)
    status = random.choice(status_academico)
    pcd = random.choice([True, False])
    escola_origem = random.choice(escolas_origem)
    forma_ingresso = random.choice(formas_ingresso)
    ira = round(random.uniform(4.0, 10.0), 1)
    
    # Datas
    data_ingresso = data_ingresso_base
    data_nascimento = gerar_data_aleatoria(date(2002, 1, 1), date(2004, 12, 31)).strftime('%Y-%m-%d')
    data_egresso = ''
    if status == 'Formado':
        data_egresso = gerar_data_aleatoria(data_ingresso_base + timedelta(days=60), date(2026, 12, 31)).strftime('%Y-%m-%d')
    elif status == 'Evadido':
        data_egresso = gerar_data_aleatoria(data_ingresso_base + timedelta(days=60), date(2026, 12, 31)).strftime('%Y-%m-%d')
    
    # Monta a linha do aluno
    aluno = {
        'matricula_id': matricula_id,
        'nome_completo': nome_completo,
        'curso_codigo': curso_codigo,
        'turma_periodo': turma_periodo,
        'turno': turno,
        'status_academico': status,
        'data_ingresso': data_ingresso.strftime('%Y-%m-%d'),
        'data_egresso': data_egresso,
        'data_nascimento': data_nascimento,
        'sexo': genero_sexo,
        'estado_civil': random.choice(estados_civis),
        'cor_raca': random.choice(cores_raca),
        'pcd': pcd,
        'escola_origem': escola_origem,
        'forma_ingresso': forma_ingresso,
        'ira': ira
    }
    
    return aluno

def criar_csv_alunos(nome_arquivo, quantidade_alunos, start_id, turma_periodo, data_ingresso_base):
    """Cria um arquivo CSV com a quantidade de alunos e período especificados."""
    with open(nome_arquivo, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=['matricula_id', 'nome_completo', 'curso_codigo', 'turma_periodo', 'turno', 'status_academico', 'data_ingresso', 'data_egresso', 'data_nascimento', 'sexo', 'estado_civil', 'cor_raca', 'pcd', 'escola_origem', 'forma_ingresso', 'ira'])
        writer.writeheader()
        
        for i in range(quantidade_alunos):
            matricula_id = start_id + i
            aluno = gerar_aluno(matricula_id, turma_periodo, data_ingresso_base)
            writer.writerow(aluno)
    
    print(f"Arquivo '{nome_arquivo}' criado com sucesso com {quantidade_alunos} alunos.")

# Gerar arquivos CSV com diferentes períodos e quantidades
criar_csv_alunos('alunos_periodo_2022_1.csv', random.randint(50, 100), 20220001, '2022.1', date(2022, 2, 15))
criar_csv_alunos('alunos_periodo_2023_2.csv', random.randint(50, 100), 20230001, '2023.2', date(2023, 8, 1))
criar_csv_alunos('alunos_periodo_2024_1.csv', random.randint(50, 100), 20240001, '2024.1', date(2024, 3, 1))
criar_csv_alunos('alunos_periodo_2025_1.csv', random.randint(50, 100), 20250001, '2025.1', date(2025, 2, 10))
criar_csv_alunos('alunos_periodo_2025_2.csv', random.randint(50, 100), 20250501, '2025.2', date(2025, 8, 5))
criar_csv_alunos('alunos_periodo_2026_1.csv', random.randint(50, 100), 20260001, '2026.1', date(2026, 2, 12))
criar_csv_alunos('alunos_periodo_2026_2.csv', random.randint(50, 100), 20260501, '2026.2', date(2026, 8, 10))

# Gerar o arquivo com 1.500 alunos e mais variedade de cursos
criar_csv_alunos('alunos_geral.csv', 1500, 20250001, '2025.1', date(2025, 2, 10))