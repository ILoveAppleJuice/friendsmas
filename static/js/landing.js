/* Front page: Sign Up / Log In. Log In opens the name box, then logs in. */
(() => {
    const form = document.getElementById("login-form");
    const error = field(form, "error");
    const submit = form.querySelector('[type="submit"]');
    const fields = field(form, "fields");
    const back = field(form, "back");
    const signupLink = document.getElementById("signup-link");

    // Already logged in? Go straight to the home page.
    api("/api/me").then((res) => {
        if (res.ok) location.href = "/home";
    });

    function setLoginOpen(open) {
        fields.hidden = !open;
        back.hidden = !open;
        signupLink.hidden = open;
        showError(error, "");
        if (open) form.elements.name.focus();
    }

    // The first tap on Log In only opens the name box. This runs on click,
    // before the browser checks the (still hidden) required name box.
    submit.addEventListener("click", (e) => {
        if (fields.hidden) {
            e.preventDefault();
            setLoginOpen(true);
        }
    });
    back.addEventListener("click", () => setLoginOpen(false));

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
