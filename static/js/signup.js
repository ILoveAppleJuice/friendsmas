/* Sign up page: show the questions when Secret Santa is switched on,
   send the form as JSON, then go to the home page. */
(() => {
    const form = document.getElementById("signup-form");
    const error = field(form, "error");
    const submit = form.querySelector('[type="submit"]');
    // No switch once the draw has happened (signup.html leaves it out)
    const santa = form.elements.ss_participant || { checked: false, addEventListener() {} };
    const questions = document.getElementById("questions");

    // Questions only show when the switch is on. Run once at the start too,
    // because the browser can restore a checked box when you press Back.
    const syncQuestions = () => { questions.hidden = !santa.checked; };
    santa.addEventListener("change", syncQuestions);
    syncQuestions();

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        showError(error, "");

        // Answers are the fields named "q:<question>". Skip them if the
        // switch is off, even if someone filled them in first.
        const preferences = {};
        if (santa.checked) {
            for (const [key, value] of new FormData(form)) {
                if (key.startsWith("q:")) preferences[key.slice(2)] = value.trim();
            }
        }

        submit.disabled = true;
        const res = await api("/api/signup", {
            name: form.elements.name.value.trim(),
            ss_participant: santa.checked,
            preferences,
        });
        submit.disabled = false;

        if (res.ok) {
            location.href = "/home";
        } else {
            showError(error, res.error);
            error.scrollIntoView({ behavior: "smooth", block: "center" });
        }
    });
})();
