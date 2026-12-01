document.addEventListener('DOMContentLoaded', () => {
    if (window.bootstrap) {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(element => {
            bootstrap.Tooltip.getOrCreateInstance(element);
        });
        document.querySelectorAll('[data-bs-toggle="popover"]').forEach(element => {
            bootstrap.Popover.getOrCreateInstance(element);
        });
    }

    const $ = window.jQuery;
    if ($?.fn.metisMenu) $('#side-menu').metisMenu();
    if ($?.fn.slimScroll) $('.full-height-scroll').slimScroll({height: '100%'});

    document.addEventListener('click', event => {
        const button = event.target.closest('.ibox .collapse-link, .ibox .close-link, .ibox .fullscreen-link');
        if (!button) return;

        event.preventDefault();
        const card = button.closest('.ibox');
        if (button.classList.contains('close-link')) {
            card.remove();
        } else if (button.classList.contains('fullscreen-link')) {
            card.classList.toggle('fullscreen');
            window.dispatchEvent(new Event('resize'));
        } else {
            const content = card.querySelector(':scope > .ibox-content');
            if (!content) return;
            content.hidden = !content.hidden;
            button.setAttribute('aria-expanded', String(!content.hidden));
            button.querySelector('i')?.classList.toggle('fa-chevron-down', content.hidden);
            button.querySelector('i')?.classList.toggle('fa-chevron-up', !content.hidden);
        }
    });
});
