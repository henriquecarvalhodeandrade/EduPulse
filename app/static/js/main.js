import { renderPlotlyChart } from './services/chartService.js';

// Não precisamos mais das variáveis globais dos gráficos (chartCursos, etc.)

function updateDashboard(filters = {}) {
    const params = new URLSearchParams(filters);
    const url = `/api/dados_dashboard?${params.toString()}`;

    // Opcional: Adicionar um indicador de loading aqui

    fetch(url)
        .then(response => {
            if (!response.ok) { throw new Error(`HTTP error! status: ${response.status}`); }
            return response.json();
        })
        .then(dados => {
            renderGraficoCursos(dados.cursos_chart);
            renderGraficoStatus(dados.status_chart);
            renderGraficoEvasaoCurso(dados.evasao_curso_chart);
            // Gráfico de ingresso não foi incluído no seu HTML, mas a função está aqui se precisar
            // renderGraficoEvasaoIngresso(dados.evasao_ingresso_chart);
            renderGraficoEvasaoCoorte(dados.evasao_coorte_chart);
        })
        .catch(error => console.error("Erro ao buscar dados do dashboard:", error));
}

// --- Funções de renderização de gráficos CONVERTIDAS para Plotly ---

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
        margin: { l: 50, r: 20, b: 100, t: 40 } // Ajuste de margens para caber os labels
    };

    renderPlotlyChart('graficoCursos', data, layout);
}

function renderGraficoStatus(dados) {
    const data = [{
        labels: dados.labels || [],
        values: dados.data || [], // Plotly usa 'values' em vez de 'data'
        type: 'pie',
        marker: { colors: ['rgba(5, 150, 105, 0.9)', 'rgba(219, 39, 119, 0.9)', 'rgba(245, 158, 11, 0.9)', 'rgba(79, 70, 229, 0.9)'] }
    }];

    const layout = {
        title: 'Visão Geral por Status',
        showlegend: true,
        height: 300, // Ajustar altura para o espaço disponível
        margin: { l: 20, r: 20, b: 20, t: 40 }
    };

    renderPlotlyChart('graficoStatus', data, layout);
}

function renderGraficoEvasaoCurso(dados) {
    // Para barras horizontais no Plotly, trocamos x e y e definimos a orientação
    const data = [{
        x: dados.data || [],
        y: dados.labels || [],
        type: 'bar',
        orientation: 'h', // Define o gráfico como horizontal
        marker: { color: 'rgba(220, 38, 38, 0.7)' }
    }];

    const layout = {
        title: 'Evasão por Curso',
        xaxis: { title: 'Nº de Alunos Evadidos' },
        margin: { l: 200, r: 20, b: 50, t: 40 } // Aumentar margem esquerda para os nomes dos cursos
    };

    renderPlotlyChart('graficoEvasaoCurso', data, layout);
}

function renderGraficoEvasaoCoorte(dados) {
    const data = [{
        x: dados.labels || [],
        y: dados.data || [],
        type: 'scatter', // Gráfico de linha no Plotly é um tipo de 'scatter'
        mode: 'lines+markers',
        fill: 'tozeroy', // Preenche a área abaixo da linha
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

// A função popularFiltros e os EventListeners permanecem EXATAMENTE IGUAIS.
// Copie e cole a partir daqui sem alterações.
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
            if (!filtrosAtivos[key]) { delete filtrosAtivos[key]; }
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