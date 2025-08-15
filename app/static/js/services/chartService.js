/**
 * Renderiza ou atualiza um gráfico Plotly.
 * @param {string} divId - O ID do elemento DIV onde o gráfico será renderizado.
 * @param {Array} data - O array de 'traces' (dados do gráfico).
 * @param {object} layout - O objeto de layout (títulos, eixos, etc.).
 */
export function renderPlotlyChart(divId, data, layout) {
    // Configurações para tornar o gráfico responsivo e remover botões desnecessários
    const config = {
        responsive: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['pan2d', 'select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d', 'autoScale2d']
    };
    Plotly.newPlot(divId, data, layout, config);
}