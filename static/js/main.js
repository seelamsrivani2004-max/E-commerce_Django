// Cart & UI Interactions
document.addEventListener('DOMContentLoaded', () => {
    // Enable Bootstrap tooltips if any
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Fade out success messages automatically
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 4000);
    });

    // Auto-scroll the homepage product strip
    const scrollingGallery = document.getElementById('scrollingGallery');
    if (scrollingGallery) {
        const track = scrollingGallery.querySelector('.scrolling-gallery-track');
        let scrollAmount = 0;
        let speed = 0.6; // pixels per frame
        let requestId = null;

        const step = () => {
            scrollAmount += speed;
            if (scrollAmount >= track.scrollWidth / 2) {
                scrollAmount = 0;
            }
            track.style.transform = `translateX(-${scrollAmount}px)`;
            requestId = requestAnimationFrame(step);
        };

        const startScroll = () => {
            if (!requestId) {
                requestId = requestAnimationFrame(step);
            }
        };

        const stopScroll = () => {
            if (requestId) {
                cancelAnimationFrame(requestId);
                requestId = null;
            }
        };

        scrollingGallery.addEventListener('mouseenter', stopScroll);
        scrollingGallery.addEventListener('mouseleave', startScroll);
        startScroll();
    }
});
