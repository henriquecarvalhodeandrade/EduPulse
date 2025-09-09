import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta

# --- CONFIGURAÇÕES ---
NUMERO_DE_ALUNOS = 3000
ARQUIVO_DE_SAIDA = 'alunos_fake.csv'

# Cursos baseados no seu ficheiro run.py
CURSOS = {
    'ADS01': {'nome': 'Análise e Desenvolvimento de Sistemas', 'duracao_semestres': 6},
    'PED01': {'nome': 'Pedagogia', 'duracao_semestres': 8},
    'ARQ01': {'nome': 'Arquitetura e Urbanismo', 'duracao_semestres': 10},
    'DES01': {'nome': 'Design de Interiores', 'duracao_semestres': 4}
}

ANOS_DE_INGRESSO = [2020, 2021, 2022, 2023, 2024]

# Opções para os campos demográficos
OPCOES = {
    'sexo': ['Masculino', 'Feminino'],
    'cor_raca': ['Branca', 'Parda', 'Preta', 'Indígena', 'Amarela'],
    'escola_origem': ['Pública', 'Particular'],
    'forma_ingresso': ['Vestibular', 'ENEM/SISU', 'Transferência'],
    'estado_civil': ['Solteiro(a)', 'Casado(a)', 'Divorciado(a)', 'Viúvo(a)'],
    'turno': ['Matutino', 'Vespertino', 'Noturno']
}

# Probabilidades da simulação da trajetória do aluno
PROBABILIDADES_STATUS = {
    'Formado': 0.65,
    'Evadido': 0.25,
    'Trancado': 0.05,
    'Ativo': 0.05 
}

# --- FUNÇÃO PRINCIPAL ---

def gerar_dados_fake():
    """
    Gera um arquivo CSV com dados de alunos para o sistema EduPulse.
    """
    fake = Faker('pt_BR')
    dados_alunos = []
    matriculas_geradas = set()

    print(f"Gerando {NUMERO_DE_ALUNOS} registros de alunos...")

    for i in range(NUMERO_DE_ALUNOS):
        while True:
            matricula_id = f"FA{random.randint(2020, 2025)}{random.randint(10000, 99999)}"
            if matricula_id not in matriculas_geradas:
                matriculas_geradas.add(matricula_id)
                break

        curso_codigo = random.choice(list(CURSOS.keys()))
        ano_ingresso = random.choice(ANOS_DE_INGRESSO)
        semestre_ingresso = random.choice([1, 2])
        turma_periodo = f"{ano_ingresso}.{semestre_ingresso}"
        mes_ingresso = 2 if semestre_ingresso == 1 else 8
        data_ingresso = datetime(ano_ingresso, mes_ingresso, random.randint(1, 15))

        status_academico = random.choices(
            list(PROBABILIDADES_STATUS.keys()), 
            weights=list(PROBABILIDADES_STATUS.values()), 
            k=1
        )[0]

        data_egresso = None
        ira = None
        frequencia = None # --- MUDANÇA
        duracao_curso_meses = CURSOS[curso_codigo]['duracao_semestres'] * 6

        if status_academico == 'Formado':
            meses_para_formar = duracao_curso_meses + random.randint(0, 12)
            data_egresso = data_ingresso + timedelta(days=meses_para_formar * 30.44)
            ira = round(random.uniform(7.5, 9.8), 2)
            frequencia = round(random.uniform(85.0, 100.0), 1) # --- MUDANÇA
        
        elif status_academico == 'Evadido':
            meses_para_evadir = random.randint(6, duracao_curso_meses - 6)
            data_egresso = data_ingresso + timedelta(days=meses_para_evadir * 30.44)
            ira = round(random.uniform(2.0, 6.0), 2)
            frequencia = round(random.uniform(40.0, 80.0), 1) # --- MUDANÇA
        
        elif status_academico == 'Trancado':
            ira = round(random.uniform(5.0, 7.5), 2)
            frequencia = round(random.uniform(70.0, 90.0), 1) # --- MUDANÇA
        
        elif status_academico == 'Ativo':
            if (datetime.now() - data_ingresso).days / 30.44 > duracao_curso_meses:
                status_academico = 'Evadido' # Jubilado
                data_egresso = data_ingresso + timedelta(days=duracao_curso_meses * 30.44)
                ira = round(random.uniform(3.0, 5.0), 2)
                frequencia = round(random.uniform(60.0, 75.0), 1) # --- MUDANÇA
            else:
                ira = round(random.uniform(6.0, 8.5), 2)
                frequencia = round(random.uniform(75.0, 95.0), 1) # --- MUDANÇA

        aluno = {
            'matricula_id': matricula_id,
            'nome_completo': fake.name(),
            'cpf': fake.cpf() if random.random() > 0.3 else None,
            'data_ingresso': data_ingresso.strftime('%Y-%m-%d'),
            'data_egresso': data_egresso.strftime('%Y-%m-%d') if data_egresso else None,
            'data_nascimento': fake.date_of_birth(minimum_age=17, maximum_age=50).strftime('%Y-%m-%d'),
            'sexo': random.choice(OPCOES['sexo']),
            'estado_civil': random.choice(OPCOES['estado_civil']),
            'cor_raca': random.choice(OPCOES['cor_raca']),
            'pcd': random.choice([True, False]),
            'escola_origem': random.choice(OPCOES['escola_origem']),
            'forma_ingresso': random.choice(OPCOES['forma_ingresso']),
            'status_academico': status_academico,
            'ira': ira,
            'frequencia_periodo': frequencia, # --- MUDANÇA
            'curso_codigo': curso_codigo,
            'turma_periodo': turma_periodo,
            'turno': random.choice(OPCOES['turno'])
        }
        dados_alunos.append(aluno)

    df = pd.DataFrame(dados_alunos)
    df.to_csv(ARQUIVO_DE_SAIDA, index=False)
    print(f"\nArquivo '{ARQUIVO_DE_SAIDA}' gerado com sucesso com {len(df)} registros!")

if __name__ == '__main__':
    gerar_dados_fake()