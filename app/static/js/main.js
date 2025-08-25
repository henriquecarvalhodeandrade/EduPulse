import { getDashboardData, getFilterOptions } from './services/apiService.js';
import { renderAllCharts } from './chartRenderer.js';

// --- Estado e Elementos do DOM ---
const loadingOverlay = document.getElementById('loading-overlay');
const filtroCurso = document.getElementById('filtroCurso');
const filtrosSecundarios = {
    periodo: document.getElementById('filtroPeriodo'),
    sexo: document.getElementById('filtroSexo'),
    pcd: document.getElementById('filtroPcd'),
    escola: document.getElementById('filtroEscola'),
    ingresso: document.getElementById('filtroIngresso'),
    raca: document.getElementById('filtroRaca'),
};

// --- Funções Principais ---

/**
 * Função principal para buscar dados e atualizar os gráficos do dashboard.
 */
async function updateDashboard() {
    loadingOverlay.classList.remove('hidden');
    try {
        const activeFilters = getActiveFilters();
        const dashboardData = await getDashboardData(activeFilters);
        renderAllCharts(dashboardData);
    } catch (error) {
        console.error("Falha ao atualizar o dashboard:", error);
    } finally {
        loadingOverlay.classList.add('hidden');
    }
}

/**
 * Popula os filtros. Se um curso for fornecido, atualiza apenas os filtros secundários.
 * @param {string|null} cursoSelecionado - O nome do curso de contexto.
 */
async function popularFiltros(cursoSelecionado = null) {
    try {
        const params = cursoSelecionado ? { curso: cursoSelecionado } : {};
        const options = await getFilterOptions(params);

        const populateSelect = (element, items) => {
            const valorAtual = element.value;
            element.innerHTML = '<option value="">Todos</option>';
            items.forEach(item => element.add(new Option(item, item)));
            // Tenta restaurar a seleção anterior se a opção ainda existir
            if (Array.from(element.options).some(opt => opt.value === valorAtual)) {
                element.value = valorAtual;
            }
        };
        
        if (!cursoSelecionado) {
            populateSelect(filtroCurso, options.cursos);
        }

        populateSelect(filtrosSecundarios.periodo, options.periodos);
        populateSelect(filtrosSecundarios.sexo, options.sexos);
        populateSelect(filtrosSecundarios.raca, options.racas);
        populateSelect(filtrosSecundarios.escola, options.escolas);
        populateSelect(filtrosSecundarios.ingresso, options.ingressos);

    } catch (error) {
        console.error("Falha ao popular os filtros:", error);
    }
}

// --- Funções Auxiliares ---

function getActiveFilters() {
    const filters = {};
    if (filtroCurso.value) {
        filters.curso = filtroCurso.value;
    }
    for (const key in filtrosSecundarios) {
        if (filtrosSecundarios[key].value) {
            filters[key] = filtrosSecundarios[key].value;
        }
    }
    return filters;
}

function resetSecondaryFilters() {
    for (const key in filtrosSecundarios) {
        filtrosSecundarios[key].value = "";
    }
}

// --- Event Listeners e Inicialização ---

async function initializeApp() {
    filtroCurso.addEventListener('change', async () => {
        resetSecondaryFilters();
        await popularFiltros(filtroCurso.value);
    });

    document.getElementById('btnAplicarFiltros').addEventListener('click', updateDashboard);
    
    document.getElementById('btnLimparFiltros').addEventListener('click', async () => {
        filtroCurso.value = "";
        resetSecondaryFilters();
        await popularFiltros();
        await updateDashboard();
    });

    await popularFiltros();
    await updateDashboard();
}

document.addEventListener('DOMContentLoaded', initializeApp);
