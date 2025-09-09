import { renderPlotlyChart } from './services/chartService.js';

/**
 * Renderiza todos os gráficos do dashboard com os dados fornecidos.
 * @param {object} data - O objeto de dados completo da API.
 */
export function renderAllCharts(data) {
    // Adicionada verificação para garantir que 'data' não é nulo
    if (!data) {
        console.error("Não foram recebidos dados da API para renderizar os gráficos.");
        return;
    }
    
    if (data.cursos_chart) renderGraficoCursos(data.cursos_chart);
    if (data.status_chart) renderGraficoStatus(data.status_chart);
    if (data.risco_evasao_chart) renderGraficoRiscoEvasao(data.risco_evasao_chart);
    if (data.evasao_curso_chart) renderGraficoEvasaoCurso(data.evasao_curso_chart);
    
    // Verificação robusta para o gráfico de trajetória
    if (data.trajetoria_coorte_chart) {
        renderGraficoDesempenhoAnual(data.trajetoria_coorte_chart);
    }
}

// Funções de renderização de gráficos gerais (sem alterações)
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


// --- MUDANÇA: Versão mais robusta e com depuração do gráfico de desempenho ---
function renderGraficoDesempenhoAnual(dados) {
    // Adicionada uma mensagem de depuração para ver os dados recebidos
    console.log("[Debug] Dados recebidos da API para o gráfico de desempenho:", dados);

    const seletorAno1 = document.getElementById('seletorAno1');
    const seletorAno2 = document.getElementById('seletorAno2');
    const seletorAnoAnalise = document.getElementById('seletorAnoAnalise');
    const graficoDiv = document.getElementById('graficoTrajetoriaCoorte');
    
    // Verificações de segurança para garantir que os dados e os seletores existem
    if (!seletorAno1 || !seletorAno2 || !seletorAnoAnalise || !graficoDiv) {
        console.error("Um ou mais elementos do seletor do gráfico não foram encontrados no HTML.");
        return;
    }
    
    // Garante que 'dados' e as suas propriedades existem antes de as utilizar
    const dadosPorAno = dados ? dados.dados_por_ano : {};
    const anosDeEstudoDisponiveis = dados ? dados.anos_de_estudo_disponiveis : [];
    const anosDeIngressoDisponiveis = dadosPorAno ? Object.keys(dadosPorAno).sort((a, b) => b.localeCompare(a)) : [];

    const limparEPopularSeletor = (seletor, opcoes, textoInicial) => {
        seletor.innerHTML = '';
        if (textoInicial) seletor.add(new Option(textoInicial.texto, textoInicial.valor));
        opcoes.forEach(opt => seletor.add(new Option(opt.texto, opt.valor)));
    };

    if (anosDeIngressoDisponiveis.length === 0) {
        graficoDiv.innerHTML = '<p class="text-center text-slate-500 p-8">Não há dados suficientes para esta análise.</p>';
        [seletorAno1, seletorAno2, seletorAnoAnalise].forEach(s => s.innerHTML = '');
        return;
    }

    // Popula os seletores
    limparEPopularSeletor(seletorAno1, anosDeIngressoDisponiveis.map(a => ({texto: a, valor: a})));
    limparEPopularSeletor(seletorAno2, anosDeIngressoDisponiveis.map(a => ({texto: a, valor: a})), {texto: 'Nenhuma', valor: ''});
    limparEPopularSeletor(seletorAnoAnalise, anosDeEstudoDisponiveis.map(a => ({texto: `${a}º Ano`, valor: a})));

    seletorAno2.value = '';

    const desenharGrafico = () => {
        const ano1Key = seletorAno1.value;
        const ano2Key = seletorAno2.value;
        const anoAnaliseKey = seletorAnoAnalise.value;
        
        let traces = [];
        const cores = { permanencia: '#28a745', evasao: '#dc3545', conclusao: '#007bff' };

        const criarTracesParaAno = (anoIngresso, isDashed = false) => {
            if (!anoIngresso || !dadosPorAno[anoIngresso] || !dadosPorAno[anoIngresso][anoAnaliseKey]) return;
            
            const dadosAno = dadosPorAno[anoIngresso][anoAnaliseKey];
            const dashStyle = isDashed ? 'dash' : 'solid';

            traces.push({
                x: dadosAno.semestres_label, y: dadosAno.permanencia_perc,
                mode: 'lines+markers', name: `Permanência (${anoIngresso})`,
                line: { color: cores.permanencia, dash: dashStyle, width: 3 }
            });
            traces.push({
                x: dadosAno.semestres_label, y: dadosAno.evasao_perc,
                mode: 'lines+markers', name: `Evasão (${anoIngresso})`,
                line: { color: cores.evasao, dash: dashStyle, width: 3 }
            });
            traces.push({
                x: dadosAno.semestres_label, y: dadosAno.conclusao_perc,
                mode: 'lines+markers', name: `Conclusão (${anoIngresso})`,
                line: { color: cores.conclusao, dash: dashStyle, width: 3 }
            });
        };

        criarTracesParaAno(ano1Key, false);
        if (ano1Key !== ano2Key) {
            criarTracesParaAno(ano2Key, true);
        }
        
        const dadosPrimeiraTurma = dadosPorAno[ano1Key] && dadosPorAno[ano1Key][anoAnaliseKey];
        const eixosX = dadosPrimeiraTurma ? dadosPrimeiraTurma.semestres_label : ['Semestre 1', 'Semestre 2'];
        
        const layout = {
            title: `Desempenho no ${anoAnaliseKey}º Ano: ${ano1Key}${ano2Key ? ' vs ' + ano2Key : ''}`,
            xaxis: { title: 'Período de Estudo', tickmode: 'array', tickvals: eixosX, ticktext: eixosX },
            yaxis: { title: 'Taxa de Alunos (%)', range: [0, 105] },
            legend: { x: 0.5, y: -0.3, xanchor: 'center', orientation: 'h' }
        };

        renderPlotlyChart(graficoDiv.id, traces, layout);
    };

    [seletorAno1, seletorAno2, seletorAnoAnalise].forEach(s => s.addEventListener('change', desenharGrafico));

    desenharGrafico();
}

function renderGraficoRiscoEvasao(dados) {
    const data = [{
        x: dados.data || [],
        y: dados.labels || [],
        type: 'bar',
        orientation: 'h',
        marker: {
            // Define cores específicas para cada nível de risco
            color: dados.labels.map(label => {
                if (label === 'Alto') return 'rgba(220, 38, 38, 0.7)'; // Vermelho
                if (label === 'Médio') return 'rgba(245, 158, 11, 0.7)'; // Amarelo
                return 'rgba(5, 150, 105, 0.7)'; // Verde
            })
        }
    }];

    const layout = {
        title: '', // O título já está no HTML
        xaxis: { title: 'Nº de Alunos' },
        yaxis: { categoryorder: 'array', categoryarray: ['Baixo', 'Médio', 'Alto'] }, // Ordena as barras
        margin: { l: 80, r: 20, b: 50, t: 20 },
        height: 250 // Altura explícita para o gráfico dentro da sua div pai
    };

    renderPlotlyChart('graficoRiscoEvasao', data, layout);
}