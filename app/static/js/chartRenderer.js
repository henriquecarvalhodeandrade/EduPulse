import { renderPlotlyChart } from './services/chartService.js';

/**
 * Renders all the dashboard charts with the provided data.
 * @param {object} data - The complete data object from the API.
 */
export function renderAllCharts(data) {
    if (data.cursos_chart) renderGraficoCursos(data.cursos_chart);
    if (data.status_chart) renderGraficoStatus(data.status_chart);
    if (data.evasao_curso_chart) renderGraficoEvasaoCurso(data.evasao_curso_chart);
    if (data.evasao_coorte_chart) renderGraficoEvasaoCoorte(data.evasao_coorte_chart);
    if (data.ingresso_status_chart) renderGraficoIngressoStatus(data.ingresso_status_chart);
}

// --- Funções de renderização de gráficos individuais ---

function renderGraficoCursos(dados) {
    const data = [{
        x: dados.labels || [],
        y: dados.data || [],
        type: 'bar',
        marker: { color: 'rgba(30, 64, 175, 0.8)' }
    }];
    const layout = {
        title: 'Total de Alunos por Curso',
        xaxis: { title: 'Curso' },
        yaxis: { title: 'Nº de Alunos' },
        margin: { l: 50, r: 20, b: 100, t: 40 }
    };
    renderPlotlyChart('graficoCursos', data, layout);
}

function renderGraficoStatus(dados) {
    const data = [{
        labels: dados.labels || [],
        values: dados.data || [],
        type: 'pie',
        marker: { colors: ['rgba(5, 150, 105, 0.9)', 'rgba(219, 39, 119, 0.9)', 'rgba(245, 158, 11, 0.9)', 'rgba(79, 70, 229, 0.9)'] }
    }];
    const layout = {
        title: 'Visão Geral por Status',
        showlegend: true,
        height: 300,
        margin: { l: 20, r: 20, b: 20, t: 40 }
    };
    renderPlotlyChart('graficoStatus', data, layout);
}

function renderGraficoEvasaoCurso(dados) {
    const data = [{
        x: dados.data || [],
        y: dados.labels || [],
        type: 'bar',
        orientation: 'h',
        marker: { color: 'rgba(220, 38, 38, 0.7)' }
    }];
    const layout = {
        title: 'Evasão por Curso',
        xaxis: { title: 'Nº de Alunos Evadidos' },
        margin: { l: 200, r: 20, b: 50, t: 40 }
    };
    renderPlotlyChart('graficoEvasaoCurso', data, layout);
}

function renderGraficoEvasaoCoorte(dados) {
    const data = [{
        x: dados.labels || [],
        y: dados.data || [],
        type: 'scatter',
        mode: 'lines+markers',
        fill: 'tozeroy',
        line: { color: 'rgba(79, 70, 229, 0.8)' },
        fillcolor: 'rgba(79, 70, 229, 0.1)'
    }];
    const layout = {
        title: 'Evasão por Coorte (Ano de Ingresso)',
        xaxis: { title: 'Ano de Ingresso' },
        yaxis: { title: 'Nº de Alunos Evadidos' }
    };
    renderPlotlyChart('graficoEvasaoCoorte', data, layout);
}

function renderGraficoIngressoStatus(dados) {
    const data = dados.series.map(serie => ({
        x: dados.labels,
        y: serie.data,
        name: serie.name,
        type: 'bar'
    }));
    const layout = {
        title: 'Status Acadêmico por Forma de Ingresso',
        barmode: 'group',
        xaxis: { title: 'Forma de Ingresso' },
        yaxis: { title: 'Nº de Alunos' }
    };
    renderPlotlyChart('graficoIngressoStatus', data, layout);
}
