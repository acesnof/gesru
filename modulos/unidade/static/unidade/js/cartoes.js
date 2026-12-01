document.addEventListener('click', (event) => {
    const action = event.target.closest(
        ':is(.unidade-layout, .unidade-popup) :is(.collapse-link, .close-link)'
    );
    const card = action?.closest('.ibox');
    if (!card) return;

    event.preventDefault();
    if (action.classList.contains('close-link')) {
        card.remove();
        return;
    }

    const content = card.querySelector(':scope > .ibox-content');
    if (!content) return;

    const expanding = getComputedStyle(content).display === 'none';
    content.style.display = expanding ? '' : 'none';
    card.classList.toggle('collapsed', !expanding);
    for (const icon of card.querySelectorAll('.collapse-link .fa-chevron-up, .collapse-link .fa-chevron-down')) {
        icon.classList.toggle('fa-chevron-up', expanding);
        icon.classList.toggle('fa-chevron-down', !expanding);
    }
    window.dispatchEvent(new Event('resize'));
});
