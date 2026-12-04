function configurarVisorImpressao(viewer, preview, resetView, toolbar) {
    let viewScale = 1;
    let viewX = 0;
    let viewY = 0;
    let drag;

    new ResizeObserver(() => {
        viewer.style.setProperty('--altura-barra-visor', `${toolbar.offsetHeight}px`);
    }).observe(toolbar);

    function updateView() {
        preview.style.transform = `translate(${viewX}px, ${viewY}px) scale(${viewScale})`;
    }

    function zoomAt(x, y, factor) {
        const next = Math.max(0.35, Math.min(3, viewScale * factor));
        viewX = x - (x - viewX) * next / viewScale;
        viewY = y - (y - viewY) * next / viewScale;
        viewScale = next;
        updateView();
    }

    viewer.addEventListener('wheel', event => {
        if (!preview.childElementCount || !event.deltaY) return;
        event.preventDefault();
        const bounds = viewer.getBoundingClientRect();
        const delta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
        const speed = Math.max(-180, Math.min(180, delta));
        zoomAt(event.clientX - bounds.left, event.clientY - bounds.top, Math.exp(-speed * 0.0015));
    }, {passive: false});

    viewer.addEventListener('pointerdown', event => {
        if (!preview.childElementCount || drag || event.button !== 0) return;
        drag = {id: event.pointerId, x: event.clientX - viewX, y: event.clientY - viewY};
        viewer.setPointerCapture(event.pointerId);
        viewer.classList.add('visor-a-arrastar');
    });
    viewer.addEventListener('pointermove', event => {
        if (drag?.id !== event.pointerId) return;
        viewX = event.clientX - drag.x;
        viewY = event.clientY - drag.y;
        updateView();
    });
    viewer.addEventListener('lostpointercapture', () => {
        drag = null;
        viewer.classList.remove('visor-a-arrastar');
    });
    viewer.addEventListener('keydown', event => {
        if (!preview.childElementCount) return;
        const moves = {ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40]};
        if (event.key === '+' || event.key === '-') {
            zoomAt(viewer.clientWidth / 2, viewer.clientHeight / 2, event.key === '+' ? 1.15 : 1 / 1.15);
        } else if (moves[event.key]) {
            viewX += moves[event.key][0];
            viewY += moves[event.key][1];
            updateView();
        } else {
            return;
        }
        event.preventDefault();
    });
    resetView.addEventListener('click', () => {
        viewScale = 1;
        viewX = viewY = 0;
        updateView();
    });

    return () => viewScale;
}
