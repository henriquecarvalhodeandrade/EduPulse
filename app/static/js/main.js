import { renderPlotlyChart } from './services/chartService.js';

// MUDANÇA 1: Referência para o elemento do loading
const loadingOverlay = document.getElementById('loading-overlay');

function updateDashboard(filters = {}) {
    const params = new URLSearchParams(filters);
    const url = `/api/dados_dashboard?${params.toString()}`;

    // MUDANÇA: Voltamos a controlar a classe de um único elemento
    loadingOverlay.classList.remove('hidden');

    fetch(url)
        .then(response => {
            if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
            return response.json();
        })
        .then(dados => {
            renderGraficoCursos(dados.cursos_chart);
            renderGraficoStatus(dados.status_chart);
            renderGraficoEvasaoCurso(dados.evasao_curso_chart);
            renderGraficoEvasaoCoorte(dados.evasao_coorte_chart);
            renderGraficoIngressoStatus(dados.ingresso_status_chart);
        })
        .catch(error => {
            console.error("Erro ao buscar dados do dashboard:", error);
        })
        .finally(() => {
            // MUDANÇA: Voltamos a controlar a classe de um único elemento
            loadingOverlay.classList.add('hidden');
        });
}

// --- Funções de renderização de gráficos ---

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

function popularFiltros() {
    fetch('/api/opcoes_filtro')
        .then(response => response.json())
        .then(opcoes => {
            document.getElementById('filtroCurso').innerHTML = '<option value="">Todos</option>';
            opcoes.cursos.forEach(item => document.getElementById('filtroCurso').add(new Option(item, item)));

            document.getElementById('filtroPeriodo').innerHTML = '<option value="">Todos</option>';
            opcoes.periodos.forEach(item => document.getElementById('filtroPeriodo').add(new Option(item, item)));

            const filtroSexo = document.getElementById('filtroSexo');
            filtroSexo.innerHTML = '<option value="">Todos</option>';
            opcoes.sexos.forEach(item => filtroSexo.add(new Option(item, item)));

            document.getElementById('filtroRaca').innerHTML = '<option value="">Todos</option>';
            opcoes.racas.forEach(item => document.getElementById('filtroRaca').add(new Option(item, item)));

            document.getElementById('filtroEscola').innerHTML = '<option value="">Todos</option>';
            opcoes.escolas.forEach(item => document.getElementById('filtroEscola').add(new Option(item, item)));

            document.getElementById('filtroIngresso').innerHTML = '<option value="">Todos</option>';
            opcoes.ingressos.forEach(item => document.getElementById('filtroIngresso').add(new Option(item, item)));
        });
}

document.addEventListener('DOMContentLoaded', () => {
    popularFiltros();
    updateDashboard();

    document.getElementById('btnAplicarFiltros').addEventListener('click', () => {
        const filtrosAtivos = {
            curso: document.getElementById('filtroCurso').value,
            periodo: document.getElementById('filtroPeriodo').value,
            sexo: document.getElementById('filtroSexo').value,
            pcd: document.getElementById('filtroPcd').value,
            escola: document.getElementById('filtroEscola').value,
            ingresso: document.getElementById('filtroIngresso').value,
            raca: document.getElementById('filtroRaca').value,
        };

        Object.keys(filtrosAtivos).forEach(key => {
            if (!filtrosAtivos[key] || filtrosAtivos[key] === "") {
                delete filtrosAtivos[key];
            }
        });

        updateDashboard(filtrosAtivos);
    });

    document.getElementById('btnLimparFiltros').addEventListener('click', () => {
        document.querySelector('#filtroCurso').value = "";
        document.querySelector('#filtroPeriodo').value = "";
        document.querySelector('#filtroSexo').value = "";
        document.querySelector('#filtroPcd').value = "";
        document.querySelector('#filtroEscola').value = "";
        document.querySelector('#filtroIngresso').value = "";
        document.querySelector('#filtroRaca').value = "";
        updateDashboard();
    });
});