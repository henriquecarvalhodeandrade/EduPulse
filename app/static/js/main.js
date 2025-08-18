import { getDashboardData, getFilterOptions } from './services/apiService.js';
import { renderAllCharts } from './chartRenderer.js';

// --- State and DOM Elements ---
const loadingOverlay = document.getElementById('loading-overlay');
const filterElements = {
    curso: document.getElementById('filtroCurso'),
    periodo: document.getElementById('filtroPeriodo'),
    sexo: document.getElementById('filtroSexo'),
    pcd: document.getElementById('filtroPcd'),
    escola: document.getElementById('filtroEscola'),
    ingresso: document.getElementById('filtroIngresso'),
    raca: document.getElementById('filtroRaca'),
};

// --- Core Functions ---

/**
 * Main function to fetch data and update the dashboard charts.
 */
async function updateDashboard() {
    loadingOverlay.classList.remove('hidden');
    try {
        const activeFilters = getActiveFilters();
        const dashboardData = await getDashboardData(activeFilters);
        renderAllCharts(dashboardData);
    } catch (error) {
        console.error("Failed to update dashboard:", error);
        // Here you could display an error message to the user
    } finally {
        loadingOverlay.classList.add('hidden');
    }
}

/**
 * Populates the filter dropdowns with options from the API.
 */
async function popularFiltros() {
    try {
        const options = await getFilterOptions();
        // Helper function to populate a single select element
        const populateSelect = (element, items) => {
            element.innerHTML = '<option value="">Todos</option>';
            items.forEach(item => element.add(new Option(item, item)));
        };
        
        populateSelect(filterElements.curso, options.cursos);
        populateSelect(filterElements.periodo, options.periodos);
        populateSelect(filterElements.sexo, options.sexos);
        populateSelect(filterElements.raca, options.racas);
        populateSelect(filterElements.escola, options.escolas);
        populateSelect(filterElements.ingresso, options.ingressos);
    } catch (error) {
        console.error("Failed to populate filters:", error);
    }
}

// --- Helper Functions ---

/**
 * Gathers the current values from all filter elements.
 * @returns {object} An object with the active filters.
 */
function getActiveFilters() {
    const filters = {};
    for (const key in filterElements) {
        if (filterElements[key].value) {
            filters[key] = filterElements[key].value;
        }
    }
    return filters;
}

/**
 * Resets all filter dropdowns to their default state.
 */
function resetFilters() {
    for (const key in filterElements) {
        filterElements[key].value = "";
    }
}

// --- Event Listeners ---

/**
 * Initializes the application by setting up event listeners and loading initial data.
 */
function initializeApp() {
    document.getElementById('btnAplicarFiltros').addEventListener('click', updateDashboard);
    
    document.getElementById('btnLimparFiltros').addEventListener('click', () => {
        resetFilters();
        updateDashboard();
    });

    popularFiltros();
    updateDashboard();
}

// --- App Initialization ---
document.addEventListener('DOMContentLoaded', initializeApp);
