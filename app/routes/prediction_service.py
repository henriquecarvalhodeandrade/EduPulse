# app/routes/prediction_service.py

from ..models import Aluno

def calcular_risco_evasao(aluno: Aluno) -> dict:
    """
    Calcula a pontuação de risco de evasão e retorna o nível e a cor.
    A análise é feita apenas para alunos com status 'Ativo' ou 'Trancado'.
    """
    # Alunos formados ou evadidos não têm risco.
    if aluno.status_academico not in ['Ativo', 'Trancado']:
        return {'pontos': 0, 'nivel': 'N/A', 'cor': 'gray'}

    pontos = 0
    
    # Regra 1: IRA Crítico
    if aluno.ira is not None and aluno.ira < 5.0:
        pontos += 50
        
    # Regra 2: Frequência Baixa
    if aluno.frequencia_periodo is not None and aluno.frequencia_periodo < 75.0:
        pontos += 50
        
    # Regra 3: IRA em Atenção
    if aluno.ira is not None and 5.0 <= aluno.ira < 7.0:
        pontos += 25
        
    # Regra 4: Status "Trancado"
    if aluno.status_academico == 'Trancado':
        pontos += 20

    # Define o nível e a cor com base na pontuação final
    if pontos >= 75:
        nivel = 'Alto'
        cor = 'red'
    elif pontos >= 40:
        nivel = 'Médio'
        cor = 'yellow'
    else:
        nivel = 'Baixo'
        cor = 'green'
        
    return {'pontos': pontos, 'nivel': nivel, 'cor': cor}