export function renderChart(canvasId, currentChartInstance, config) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    if (currentChartInstance) {
        currentChartInstance.destroy();
    }
    return new Chart(ctx, config);
}