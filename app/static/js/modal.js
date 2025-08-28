/**
 * Controla a lógica para um modal de confirmação reutilizável,
 * capaz de lidar com submissão de formulários e redirecionamento de links.
 */
document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('confirmation-modal');
    if (!modal) return; // Se o modal não existir, não faz nada.

    const modalTitle = document.getElementById('modal-title');
    const modalBody = document.getElementById('modal-body');
    const confirmButton = document.getElementById('modal-confirm-button');
    const cancelButton = document.getElementById('modal-cancel-button');
    
    // Armazena a ação a ser executada (seja um formulário ou um URL)
    let actionTarget = null;

    function showModal(triggerButton) {
        const title = triggerButton.dataset.modalTitle || 'Confirmar Ação';
        const body = triggerButton.dataset.modalBody || 'Tem a certeza de que deseja prosseguir?';
        const formId = triggerButton.dataset.formId;
        const redirectUrl = triggerButton.dataset.redirectUrl;

        // --- MUDANÇA APLICADA: Decide qual ação tomar ---
        if (formId) {
            const formElement = document.getElementById(formId);
            if (formElement) {
                actionTarget = { type: 'form', element: formElement };
            } else {
                console.error(`Formulário com ID "${formId}" não encontrado.`);
                return;
            }
        } else if (redirectUrl) {
            actionTarget = { type: 'redirect', url: redirectUrl };
        } else {
            console.error('O botão do modal não tem um data-form-id ou data-redirect-url.');
            return;
        }

        modalTitle.textContent = title;
        modalBody.textContent = body;
        modal.classList.remove('hidden');
        modal.classList.add('flex');
    }

    function hideModal() {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
        actionTarget = null; // Limpa a ação ao fechar
    }

    document.body.addEventListener('click', (event) => {
        const triggerButton = event.target.closest('.open-modal-button');
        if (triggerButton) {
            event.preventDefault();
            showModal(triggerButton);
        }
    });

    confirmButton.addEventListener('click', () => {
        if (!actionTarget) return;

        // --- MUDANÇA APLICADA: Executa a ação correta ---
        if (actionTarget.type === 'form') {
            actionTarget.element.submit();
        } else if (actionTarget.type === 'redirect') {
            window.location.href = actionTarget.url;
        }
        
        hideModal();
    });

    cancelButton.addEventListener('click', hideModal);
    modal.addEventListener('click', (event) => {
        if (event.target === modal) {
            hideModal();
        }
    });
});
