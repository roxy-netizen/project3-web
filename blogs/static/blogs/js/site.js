document.addEventListener("DOMContentLoaded", () => {
    const header = document.querySelector("[data-header]");

    if (header) {
        const updateHeader = () => {
            header.classList.toggle("is-scrolled", window.scrollY > 8);
        };

        updateHeader();
        window.addEventListener("scroll", updateHeader, { passive: true });
    }

    document.querySelectorAll(".flash").forEach((flash) => {
        let dismissed = false;

        const dismiss = () => {
            if (dismissed) {
                return;
            }
            dismissed = true;

            flash.classList.add("flash--leaving");
            window.setTimeout(() => flash.remove(), 260);
        };

        flash.querySelector(".flash__close")?.addEventListener("click", dismiss);
        window.setTimeout(dismiss, 6000);
    });
});
