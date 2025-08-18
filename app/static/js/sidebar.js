/**
 * Inicializa a funcionalidade do menu lateral (sidebar) com estado persistente e redimensionamento de gráficos.
 */
function inicializarSidebar() {
    // --- Constantes e Elementos do DOM ---
    const SIDEBAR_STATE_KEY = 'sidebarState';
    const botaoHamburger = document.getElementById('hamburger-button');
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    const mainContent = document.getElementById('main-content');
    const sidebarTexts = document.querySelectorAll('.sidebar-text');
    const sidebarLogoText = document.getElementById('sidebar-logo-text');

    // MUDANÇA: Lista de todos os IDs dos gráficos do dashboard
    const chartIDs = [
        'graficoCursos',
        'graficoStatus',
        'graficoEvasaoCurso',
        'graficoEvasaoCoorte',
        'graficoIngressoStatus'
    ];

    if (!botaoHamburger || !sidebar || !overlay || !mainContent || !sidebarLogoText) {
        console.error("Elementos da interface não encontrados para a sidebar.");
        return;
    }

    // --- Funções de Lógica ---

    function setMiniState() {
        sidebar.classList.add('w-20', 'is-mini');
        sidebar.classList.remove('w-64');
        mainContent.classList.add('md:ml-20');
        mainContent.classList.remove('md:ml-64');
        sidebarTexts.forEach(text => text.classList.add('opacity-0', 'hidden'));
        sidebarLogoText.classList.add('opacity-0', 'hidden');
    }

    function setFullState() {
        sidebar.classList.add('w-64');
        sidebar.classList.remove('w-20', 'is-mini');
        mainContent.classList.add('md:ml-64');
        mainContent.classList.remove('md:ml-20');
        sidebarTexts.forEach(text => text.classList.remove('opacity-0', 'hidden'));
        sidebarLogoText.classList.remove('opacity-0', 'hidden');
    }

    function alternarSidebar() {
        const isDesktop = window.innerWidth >= 768;
        if (isDesktop) {
            if (sidebar.classList.contains('w-64')) {
                setMiniState();
                localStorage.setItem(SIDEBAR_STATE_KEY, 'mini');
            } else {
                setFullState();
                localStorage.setItem(SIDEBAR_STATE_KEY, 'full');
            }
        } else {
            sidebar.classList.toggle('-translate-x-full');
            overlay.classList.toggle('hidden');
        }

        // MUDANÇA: Dispara o redimensionamento dos gráficos após a animação da sidebar
        setTimeout(redimensionarGraficos, 350); // 350ms é um pouco mais que a duração da transição (300ms)
    }

    function carregarEstadoInicial() {
        const savedState = localStorage.getItem(SIDEBAR_STATE_KEY);
        const isDesktop = window.innerWidth >= 768;
        if (isDesktop && savedState === 'mini') {
            setMiniState();
        } else if (isDesktop) {
            setFullState();
        } else {
            sidebar.classList.add('-translate-x-full');
            sidebar.classList.remove('md:translate-x-0');
        }
    }

    function reativarAnimacoes() {
        const flickerFixStyle = document.getElementById('sidebar-flicker-fix');
        if (flickerFixStyle) {
            flickerFixStyle.remove();
        }
    }

    // MUDANÇA: Nova função para redimensionar todos os gráficos
    function redimensionarGraficos() {
        for (const chartId of chartIDs) {
            const chartDiv = document.getElementById(chartId);
            if (chartDiv && typeof Plotly !== 'undefined') {
                Plotly.Plots.resize(chartDiv);
            }
        }
    }

    // --- Inicialização e Eventos ---

    carregarEstadoInicial();
    botaoHamburger.addEventListener('click', (event) => {
        event.stopPropagation();
        reativarAnimacoes();
        alternarSidebar();
    });
    overlay.addEventListener('click', () => {
        reativarAnimacoes();
        alternarSidebar();
    });
    window.addEventListener('load', reativarAnimacoes);
}

document.addEventListener('DOMContentLoaded', inicializarSidebar);
