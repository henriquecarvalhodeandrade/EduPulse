/**
 * Busca os dados necessários para os gráficos do dashboard a partir da API.
 * @param {object} filters - Um objeto contendo os filtros ativos.
 * @returns {Promise<object>} Uma promessa que resolve com os dados do dashboard.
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
 * Busca as opções disponíveis para os menus de filtro.
 * @param {object} filters - Um objeto com o filtro de contexto (ex: curso).
 * @returns {Promise<object>} Uma promessa que resolve com as opções de filtro.
 */
export async function getFilterOptions(filters = {}) {
    // MUDANÇA: Agora, os parâmetros de filtro são adicionados à URL.
    const params = new URLSearchParams(filters);
    const url = `/api/opcoes_filtro?${params.toString()}`;
    
    const response = await fetch(url);
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
}
