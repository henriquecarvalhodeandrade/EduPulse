/**
 * Renderiza ou atualiza um gráfico Plotly em um elemento DIV específico.
 * @param {string} divId - O ID do elemento DIV onde o gráfico será renderizado.
 * @param {Array} data - O array de 'traces' (dados do gráfico).
 * @param {object} layout - O objeto de layout específico para este gráfico.
 */
export function renderPlotlyChart(divId, data, layout) {
    // SUGESTÃO 2: Verificação de Robustez
    // Garante que o elemento para o gráfico existe na página antes de continuar.
    const chartDiv = document.getElementById(divId);
    if (!chartDiv) {
        console.error(`Elemento com ID "${divId}" não foi encontrado no DOM.`);
        return;
    }

    // SUGESTÃO 1: Layout Padrão para Consistência Visual
    // Define um estilo base para todos os gráficos da aplicação.
    const baseLayout = {
        font: {
            family: 'sans-serif',
            size: 12,
            color: '#7f8c8d' // Cinza médio da sua paleta
        },
        paper_bgcolor: 'rgba(0,0,0,0)', // Fundo do papel transparente
        plot_bgcolor: 'rgba(0,0,0,0)',  // Fundo da área do gráfico transparente
        margin: { l: 50, r: 20, b: 40, t: 40 }, // Margens padrão
        title: {
            font: {
                size: 16,
                color: '#2C3E50' // Azul escuro da sua paleta
            }
        }
    };

    // Mescla o layout base com o layout específico do gráfico.
    // As propriedades do 'layout' específico sobrescrevem as do 'baseLayout'.
    const finalLayout = { ...baseLayout, ...layout };
    
    // Configurações para tornar o gráfico responsivo e remover botões desnecessários.
    const config = {
        responsive: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['pan2d', 'select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d', 'toggleSpikelines']
    };

    // Renderiza o gráfico.
    Plotly.newPlot(chartDiv, data, finalLayout, config);
}
