import { renderPlotlyChart } from './services/chartService.js';

/**
 * Renderiza todos os gráficos do dashboard com os dados fornecidos.
 * @param {object} data - O objeto de dados completo da API.
 */
export function renderAllCharts(data) {
    if (data.cursos_chart) renderGraficoCursos(data.cursos_chart);
    if (data.status_chart) renderGraficoStatus(data.status_chart);
    if (data.evasao_curso_chart) renderGraficoEvasaoCurso(data.evasao_curso_chart);
    // MUDANÇA: Chama a nova função para o gráfico de trajetória
    if (data.trajetoria_coorte_chart) renderGraficoTrajetoriaCoorte(data.trajetoria_coorte_chart);
}

// --- Funções de renderização de gráficos gerais (sem alterações) ---
function renderGraficoCursos(dados) {
    const data = [{ x: dados.labels || [], y: dados.data || [], type: 'bar', marker: { color: 'rgba(30, 64, 175, 0.8)' } }];
    const layout = { title: 'Total de Alunos por Curso', xaxis: { title: 'Curso' }, yaxis: { title: 'Nº de Alunos' }, margin: { l: 50, r: 20, b: 100, t: 40 } };
    renderPlotlyChart('graficoCursos', data, layout);
}
function renderGraficoStatus(dados) {
    const data = [{ labels: dados.labels || [], values: dados.data || [], type: 'pie', marker: { colors: ['rgba(5, 150, 105, 0.9)', 'rgba(219, 39, 119, 0.9)', 'rgba(245, 158, 11, 0.9)', 'rgba(79, 70, 229, 0.9)'] } }];
    const layout = { title: 'Visão Geral por Status', showlegend: true, height: 300, margin: { l: 20, r: 20, b: 20, t: 40 } };
    renderPlotlyChart('graficoStatus', data, layout);
}
function renderGraficoEvasaoCurso(dados) {
    const data = [{ x: dados.data || [], y: dados.labels || [], type: 'bar', orientation: 'h', marker: { color: 'rgba(220, 38, 38, 0.7)' } }];
    const layout = { title: 'Evasão por Curso', xaxis: { title: 'Nº de Alunos Evadidos' }, margin: { l: 200, r: 20, b: 50, t: 40 } };
    renderPlotlyChart('graficoEvasaoCurso', data, layout);
}

// --- MUDANÇA: Nova função para o gráfico avançado de trajetória ---
function renderGraficoTrajetoriaCoorte(dados) {
    const seletorCoorte = document.getElementById('seletorCoorte');
    const anosCoorte = Object.keys(dados).sort((a, b) => b - a); // Ordena do mais recente para o mais antigo

    // Limpa e popula o seletor de coortes
    seletorCoorte.innerHTML = '';
    if (anosCoorte.length === 0) {
        document.getElementById('graficoTrajetoriaCoorte').innerHTML = '<p class="text-center text-slate-500 p-8">Não há dados suficientes para a análise de trajetória com os filtros selecionados.</p>';
        return;
    }
    
    anosCoorte.forEach(ano => seletorCoorte.add(new Option(ano, ano)));

    // Função para desenhar o gráfico para uma coorte específica
    const desenharGrafico = (ano) => {
        const dadosCoorte = dados[ano];
        if (!dadosCoorte) return;

        const tracePermanencia = {
            x: dadosCoorte.anos,
            y: dadosCoorte.permanencia_perc,
            mode: 'lines+markers',
            name: 'Permanência (%)',
            line: { color: 'rgba(30, 64, 175, 1)', width: 3 }
        };
        const traceEvasao = {
            x: dadosCoorte.anos,
            y: dadosCoorte.evasao_perc,
            mode: 'lines+markers',
            name: 'Evasão Acum. (%)',
            line: { color: 'rgba(220, 38, 38, 1)', width: 2 }
        };
        const traceConclusao = {
            x: dadosCoorte.anos,
            y: dadosCoorte.conclusao_perc,
            mode: 'lines+markers',
            name: 'Conclusão Acum. (%)',
            line: { color: 'rgba(5, 150, 105, 1)', width: 2 }
        };

        const layout = {
            title: `Trajetória da Coorte de ${ano}`,
            xaxis: { title: 'Anos Desde o Ingresso' },
            yaxis: { title: 'Percentagem de Alunos (%)', range: [0, 100] },
            legend: { x: 0.01, y: 0.99 }
        };

        renderPlotlyChart('graficoTrajetoriaCoorte', [tracePermanencia, traceEvasao, traceConclusao], layout);
    };

    // Adiciona o evento para redesenhar o gráfico quando o seletor muda
    seletorCoorte.addEventListener('change', () => {
        desenharGrafico(seletorCoorte.value);
    });

    // Desenha o gráfico para a coorte mais recente por defeito
    desenharGrafico(anosCoorte[0]);
}
