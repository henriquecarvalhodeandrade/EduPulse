# app/routes/services.py

from datetime import datetime
from typing import Tuple
import pandas as pd
from .. import db
from ..models import Aluno, Turma, Curso

# --- Funções Auxiliares (Aplicando o Princípio da Responsabilidade Única) ---

def _atualizar_aluno_existente(aluno: Aluno, dados_linha: pd.Series) -> None:
    """
    Atualiza um objeto Aluno existente com dados de uma linha do DataFrame.
    Esta função tem a responsabilidade ÚNICA de atualizar um aluno.
    """
    aluno.nome_completo = dados_linha.get('nome_completo', aluno.nome_completo)
    aluno.status_academico = dados_linha.get('status_academico', aluno.status_academico)
    
    if dados_linha.get('renda_bruta_familiar') is not None:
        aluno.renda_bruta_familiar = float(dados_linha.get('renda_bruta_familiar') or 0.0)
    
    # Adicione outras lógicas de atualização de campos aqui...

def _criar_novo_aluno(dados_linha: pd.Series, turma_id: int) -> Aluno:
    """
    Cria uma nova instância de Aluno a partir de uma linha do DataFrame.
    Esta função tem a responsabilidade ÚNICA de criar um novo aluno.
    """
    return Aluno(
        matricula_id=dados_linha.get('matricula_id'),
        nome_completo=dados_linha.get('nome_completo'),
        turma_id=turma_id,
        cpf=dados_linha.get('cpf'),
        data_ingresso=datetime.strptime(dados_linha['data_ingresso'], '%Y-%m-%d').date() if dados_linha.get('data_ingresso') else None,
        data_nascimento=datetime.strptime(dados_linha['data_nascimento'], '%Y-%m-%d').date() if dados_linha.get('data_nascimento') else None,
        sexo=dados_linha.get('sexo'),
        cor_raca=dados_linha.get('cor_raca'),
        pcd=bool(dados_linha.get('pcd')),
        renda_bruta_familiar=float(dados_linha.get('renda_bruta_familiar') or 0.0),
        escola_origem=dados_linha.get('escola_origem'),
        forma_ingresso=dados_linha.get('forma_ingresso'),
        status_academico=dados_linha.get('status_academico', 'Ativo')
    )

# --- Função Principal (Agora atua como um Orquestrador) ---

def processar_importacao_alunos(dataframe: pd.DataFrame) -> Tuple[int, int]:
    """
    Orquestra o processo de importação de alunos a partir de um DataFrame.

    Itera sobre cada linha, busca por entidades relacionadas, e decide se
    deve criar um novo aluno ou atualizar um existente, delegando a ação
    para funções auxiliares. Gerencia a transação com o banco de dados.

    Args:
        dataframe (pd.DataFrame): O DataFrame contendo os dados dos alunos.

    Returns:
        Tuple[int, int]: Uma tupla contendo (alunos_adicionados, alunos_atualizados).
    
    Raises:
        Exception: Lança uma exceção se ocorrer um erro durante o commit,
                   após fazer o rollback da sessão.
    """
    alunos_adicionados = 0
    alunos_atualizados = 0

    try:
        for index, row in dataframe.iterrows():
            # Busca por Curso e Turma
            curso = Curso.query.filter_by(codigo_curso=row.get('curso_codigo')).first()
            if not curso:
                continue

            turma = Turma.query.filter_by(periodo=row.get('turma_periodo'), curso_id=curso.id).first()
            if not turma:
                continue

            # Busca por Aluno existente
            aluno_existente = Aluno.query.filter_by(matricula_id=row.get('matricula_id')).first()

            if aluno_existente:
                # Delega a responsabilidade de ATUALIZAR
                _atualizar_aluno_existente(aluno_existente, row)
                alunos_atualizados += 1
            else:
                # Delega a responsabilidade de CRIAR
                novo_aluno = _criar_novo_aluno(row, turma.id)
                db.session.add(novo_aluno)
                alunos_adicionados += 1
        
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        # Lança a exceção para ser tratada na camada de rotas
        raise e

    return alunos_adicionados, alunos_atualizados
