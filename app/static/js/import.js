document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('arquivo_csv');
    const fileSelectButton = document.getElementById('file-select-button');
    const fileNameDisplay = document.getElementById('file-name');

    // Previne o comportamento padrão do navegador para o drag-and-drop
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Lida com o arrastar sobre a zona
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('border-blue-500', 'bg-blue-50'), false);
    });

    // Lida com o sair da zona
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('border-blue-500', 'bg-blue-50'), false);
    });

    // Lida com o ficheiro solto
    dropZone.addEventListener('drop', (e) => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    }, false);

    // Lida com a seleção de arquivo via botão
    fileSelectButton.addEventListener('click', () => {
        fileInput.click();
    });

    // Lida com o arquivo selecionado
    fileInput.addEventListener('change', (e) => {
        handleFile(e.target.files[0]);
    });

    function handleFile(file) {
        if (file && file.name.endsWith('.csv')) {
            // Atribui o arquivo ao input de formulário escondido
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            fileInput.files = dataTransfer.files;
            
            // Mostra o nome do arquivo
            fileNameDisplay.textContent = `Arquivo selecionado: ${file.name}`;
            fileNameDisplay.classList.remove('text-red-600');
            fileNameDisplay.classList.add('text-blue-600');
        } else {
            // Se o formato estiver incorreto, limpa o input e avisa o usuário
            fileInput.value = '';
            fileNameDisplay.textContent = 'Por favor, selecione um arquivo .csv.';
            fileNameDisplay.classList.remove('text-blue-600');
            fileNameDisplay.classList.add('text-red-600');
        }
    }
});