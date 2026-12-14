/* Front page: log in by name. */
(() => {
    const form = document.getElementById("login-form");
    const error = field(form, "error");
    const submit = form.querySelector('[type="submit"]');

    // Already logged in? Go straight to the home page.
    api("/api/me").then((res) => {
        if (res.ok) location.href = "/home";
    });

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        showError(error, "");
        submit.disabled = true;

        const res = await api("/api/login", { name: form.elements.name.value.trim() });

        submit.disabled = false;
        if (res.ok) {
            location.href = "/home";
        } else if (res.status === 404 && !(res.data && res.data.error)) {
            showError(error, "We couldn’t find that name. Did you sign up?");
        } else {
            showError(error, res.error);
        }
    });
})();
