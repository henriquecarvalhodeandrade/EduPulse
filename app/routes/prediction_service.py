# app/routes/prediction_service.py

from ..models import Aluno


# ---------------------------------------------------------------------------
# Pesos de cada fator de risco
# ---------------------------------------------------------------------------
_PESOS = {
    'ira_critico':        40,   # IRA < 5.0
    'ira_atencao':        20,   # 5.0 <= IRA < 7.0
    'frequencia_baixa':   35,   # Frequência < 75 %
    'frequencia_atencao': 15,   # 75 % <= Frequência < 85 %
    'trancado':           20,   # Status Trancado
    'renda_muito_baixa':  15,   # Renda familiar <= 1 salário mínimo
    'renda_baixa':         8,   # 1 < Renda <= 2 salários mínimos
    'pcd':                10,   # Pessoa com Deficiência
    'escola_publica':      5,   # Escola de origem pública
}

_SALARIO_MINIMO = 1_518.0      # Valor de referência (2025)

# Limites de classificação
_LIMITE_ALTO  = 60
_LIMITE_MEDIO = 30


def calcular_risco_evasao(aluno: Aluno) -> dict:
    """
    Calcula a pontuação de risco de evasão com base em múltiplos fatores
    socioeconômicos e acadêmicos.

    Retorna um dicionário com:
      - pontos   : pontuação total
      - nivel    : 'Alto', 'Médio', 'Baixo' ou 'N/A'
      - cor      : 'red', 'yellow', 'green' ou 'gray'
      - fatores  : lista de strings descrevendo cada fator detectado
    """
    if aluno.status_academico not in ('Ativo', 'Trancado'):
        return {'pontos': 0, 'nivel': 'N/A', 'cor': 'gray', 'fatores': []}

    pontos  = 0
    fatores = []

    # --- Desempenho Acadêmico (IRA) ---
    if aluno.ira is not None:
        if aluno.ira < 5.0:
            pontos += _PESOS['ira_critico']
            fatores.append(f'IRA crítico ({aluno.ira:.1f})')
        elif aluno.ira < 7.0:
            pontos += _PESOS['ira_atencao']
            fatores.append(f'IRA em atenção ({aluno.ira:.1f})')

    # --- Frequência ---
    if aluno.frequencia_periodo is not None:
        if aluno.frequencia_periodo < 75.0:
            pontos += _PESOS['frequencia_baixa']
            fatores.append(f'Frequência baixa ({aluno.frequencia_periodo:.0f}%)')
        elif aluno.frequencia_periodo < 85.0:
            pontos += _PESOS['frequencia_atencao']
            fatores.append(f'Frequência em atenção ({aluno.frequencia_periodo:.0f}%)')

    # --- Status Acadêmico ---
    if aluno.status_academico == 'Trancado':
        pontos += _PESOS['trancado']
        fatores.append('Matrícula trancada')

    # --- Renda Familiar ---
    if aluno.renda_bruta_familiar is not None and aluno.renda_bruta_familiar > 0:
        if aluno.renda_bruta_familiar <= _SALARIO_MINIMO:
            pontos += _PESOS['renda_muito_baixa']
            fatores.append(f'Renda muito baixa (≤ 1 SM)')
        elif aluno.renda_bruta_familiar <= 2 * _SALARIO_MINIMO:
            pontos += _PESOS['renda_baixa']
            fatores.append(f'Renda baixa (≤ 2 SM)')

    # --- PCD ---
    if aluno.pcd:
        pontos += _PESOS['pcd']
        fatores.append('Pessoa com Deficiência (PCD)')

    # --- Escola de Origem ---
    if aluno.escola_origem == 'Pública':
        pontos += _PESOS['escola_publica']
        fatores.append('Escola pública de origem')

    # --- Classificação final ---
    if pontos >= _LIMITE_ALTO:
        nivel, cor = 'Alto', 'red'
    elif pontos >= _LIMITE_MEDIO:
        nivel, cor = 'Médio', 'yellow'
    else:
        nivel, cor = 'Baixo', 'green'

    return {'pontos': pontos, 'nivel': nivel, 'cor': cor, 'fatores': fatores}
