import { renderChart } from './services/chartService.js';

let chartCursos, chartStatus;

function updateDashboard(filters = {}) {
    const params = new URLSearchParams(filters);
    const url = `/api/dados_dashboard?${params.toString()}`;

    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(dados => {
            renderGraficoCursos(dados.cursos_chart);
            renderGraficoStatus(dados.status_chart);
        })
        .catch(error => console.error("Erro ao buscar dados do dashboard:", error));
}

function renderGraficoCursos(dados) {
    const config = {
        type: 'bar',
        data: {
            labels: dados.labels || [],
            datasets: [{ label: 'Total de Alunos', data: dados.data || [], backgroundColor: 'rgba(30, 64, 175, 0.8)' }]
        },
        options: { responsive: true }
    };
    chartCursos = renderChart('graficoCursos', chartCursos, config);
}

function renderGraficoStatus(dados) {
    const config = {
        type: 'pie',
        data: {
            labels: dados.labels || [],
            datasets: [{ label: 'Status', data: dados.data || [], backgroundColor: ['rgba(5, 150, 105, 0.9)', 'rgba(219, 39, 119, 0.9)', 'rgba(245, 158, 11, 0.9)'], hoverOffset: 4 }]
        },
        options: { responsive: true }
    };
    chartStatus = renderChart('graficoStatus', chartStatus, config);
}

function popularFiltros() {
    fetch('/api/opcoes_filtro')
        .then(response => response.json())
        .then(opcoes => {
            const filtroCurso = document.getElementById('filtroCurso');
            opcoes.cursos.forEach(curso => filtroCurso.add(new Option(curso, curso)));
            
            const filtroPeriodo = document.getElementById('filtroPeriodo');
            opcoes.periodos.forEach(periodo => filtroPeriodo.add(new Option(periodo, periodo)));
            
            const filtroGenero = document.getElementById('filtroGenero');
            opcoes.generos.forEach(genero => filtroGenero.add(new Option(genero, genero)));
        });
}

document.addEventListener('DOMContentLoaded', () => {
    popularFiltros();
    updateDashboard();

    const btnAplicar = document.getElementById('btnAplicarFiltros');
    btnAplicar.addEventListener('click', () => {
        const curso = document.getElementById('filtroCurso').value;
        const periodo = document.getElementById('filtroPeriodo').value;
        const genero = document.getElementById('filtroGenero').value;
        const pcd = document.getElementById('filtroPcd').value;
        
        const filtrosAtivos = {};
        if (curso) filtrosAtivos.curso = curso;
        if (periodo) filtrosAtivos.periodo = periodo;
        if (genero) filtrosAtivos.genero = genero;
        if (pcd) filtrosAtivos.pcd = pcd;
        
        updateDashboard(filtrosAtivos);
    });

    const btnLimpar = document.getElementById('btnLimparFiltros');
    btnLimpar.addEventListener('click', () => {
        document.getElementById('filtroCurso').value = "";
        document.getElementById('filtroPeriodo').value = "";
        document.getElementById('filtroGenero').value = "";
        document.getElementById('filtroPcd').value = "";
        updateDashboard();
    });
});