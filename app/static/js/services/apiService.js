/**
 * Fetches the data needed for the dashboard charts from the API.
 * @param {object} filters - An object containing the active filters.
 * @returns {Promise<object>} A promise that resolves with the dashboard data.
 */
export async function getDashboardData(filters = {}) {
    const params = new URLSearchParams(filters);
    const url = `/api/dados_dashboard?${params.toString()}`;

    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
}

/**
 * Fetches the available options for the filter dropdowns.
 * @returns {Promise<object>} A promise that resolves with the filter options.
 */
export async function getFilterOptions() {
    const url = '/api/opcoes_filtro';
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
}
