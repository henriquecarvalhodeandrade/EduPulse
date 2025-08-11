document.addEventListener('DOMContentLoaded', function() {
    const hamburgerButton = document.getElementById('hamburger-button');
    const sidebar = document.getElementById('sidebar');

    if (hamburgerButton && sidebar) {
        hamburgerButton.addEventListener('click', function() {
            sidebar.classList.toggle('-translate-x-full');
        });
    }
});