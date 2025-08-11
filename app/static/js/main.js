import { renderChart } from './services/chartService.js';

let chartCursos, chartStatus, chartEvasaoCurso, chartEvasaoIngresso;

function updateDashboard(filters = {}) {
    const params = new URLSearchParams(filters);
    const url = `/api/dados_dashboard?${params.toString()}`;

    fetch(url)
        .then(response => {
            if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
            return response.json();
        })
        .then(dados => {
            renderGraficoCursos(dados.cursos_chart);
            renderGraficoStatus(dados.status_chart);
            renderGraficoEvasaoCurso(dados.evasao_curso_chart);
            renderGraficoEvasaoIngresso(dados.evasao_ingresso_chart);
        })
        .catch(error => console.error("Erro ao buscar dados do dashboard:", error));
}

// Funções de renderização de gráficos (sem alterações)
function renderGraficoCursos(dados) { const config = { type: 'bar', data: { labels: dados.labels || [], datasets: [{ label: 'Total de Alunos', data: dados.data || [], backgroundColor: 'rgba(30, 64, 175, 0.8)' }] }, options: { responsive: true } }; chartCursos = renderChart('graficoCursos', chartCursos, config); }
function renderGraficoStatus(dados) { const config = { type: 'pie', data: { labels: dados.labels || [], datasets: [{ label: 'Status', data: dados.data || [], backgroundColor: ['rgba(5, 150, 105, 0.9)', 'rgba(219, 39, 119, 0.9)', 'rgba(245, 158, 11, 0.9)', 'rgba(79, 70, 229, 0.9)'], hoverOffset: 4 }] }, options: { responsive: true } }; chartStatus = renderChart('graficoStatus', chartStatus, config); }
function renderGraficoEvasaoCurso(dados) { const config = { type: 'bar', data: { labels: dados.labels || [], datasets: [{ label: 'Nº de Alunos Evadidos', data: dados.data || [], backgroundColor: 'rgba(220, 38, 38, 0.7)' }] }, options: { responsive: true, indexAxis: 'y' } }; chartEvasaoCurso = renderChart('graficoEvasaoCurso', chartEvasaoCurso, config); }
function renderGraficoEvasaoIngresso(dados) { const config = { type: 'doughnut', data: { labels: dados.labels || [], datasets: [{ label: 'Forma de Ingresso', data: dados.data || [], backgroundColor: ['#1e3a8a', '#be123c', '#15803d', '#b45309'], hoverOffset: 4 }] }, options: { responsive: true } }; chartEvasaoIngresso = renderChart('graficoEvasaoIngresso', chartEvasaoIngresso, config); }

// Função para popular os menus de filtro
function popularFiltros() {
    fetch('/api/opcoes_filtro')
        .then(response => response.json())
        .then(opcoes => {
            // Popula os filtros existentes
            const filtroCurso = document.getElementById('filtroCurso');
            opcoes.cursos.forEach(item => filtroCurso.add(new Option(item, item)));
            
            const filtroPeriodo = document.getElementById('filtroPeriodo');
            opcoes.periodos.forEach(item => filtroPeriodo.add(new Option(item, item)));
            
            const filtroSexo = document.getElementById('filtroSexo');
            opcoes.generos.forEach(item => filtroSexo.add(new Option(item, item)));

            // Popula os NOVOS filtros
            const filtroRaca = document.getElementById('filtroRaca');
            opcoes.racas.forEach(item => filtroRaca.add(new Option(item, item)));
            
            const filtroEscola = document.getElementById('filtroEscola');
            opcoes.escolas.forEach(item => filtroEscola.add(new Option(item, item)));

            const filtroIngresso = document.getElementById('filtroIngresso');
            opcoes.ingressos.forEach(item => filtroIngresso.add(new Option(item, item)));
        });
}

document.addEventListener('DOMContentLoaded', () => {
    popularFiltros();
    updateDashboard();

    const btnAplicar = document.getElementById('btnAplicarFiltros');
    btnAplicar.addEventListener('click', () => {
        const filtrosAtivos = {
            curso: document.getElementById('filtroCurso').value,
            periodo: document.getElementById('filtroPeriodo').value,
            sexo: document.getElementById('filtroSexo').value,
            pcd: document.getElementById('filtroPcd').value,
            escola: document.getElementById('filtroEscola').value,
            ingresso: document.getElementById('filtroIngresso').value,
            raca: document.getElementById('filtroRaca').value,
        };
        
        // Remove chaves de filtros vazios para não poluir a URL
        Object.keys(filtrosAtivos).forEach(key => {
            if (!filtrosAtivos[key]) {
                delete filtrosAtivos[key];
            }
        });
        
        updateDashboard(filtrosAtivos);
    });

    const btnLimpar = document.getElementById('btnLimparFiltros');
    btnLimpar.addEventListener('click', () => {
        document.getElementById('filtroCurso').value = "";
        document.getElementById('filtroPeriodo').value = "";
        document.getElementById('filtroSexo').value = "";
        document.getElementById('filtroPcd').value = "";
        document.getElementById('filtroEscola').value = "";
        document.getElementById('filtroIngresso').value = "";
        document.getElementById('filtroRaca').value = "";
        updateDashboard();
    });
});