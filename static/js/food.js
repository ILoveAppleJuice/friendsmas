/* Food page: load the board from /api/food, draw it, re-check every 15s. */
(() => {
    const REFRESH_EVERY_MS = 15000;

    const board = document.getElementById("courses");
    const dialog = document.getElementById("dish-dialog");
    const form = document.getElementById("dish-form");
    const formError = field(form, "error");
    const submit = form.querySelector('[type="submit"]');

    let lastResponse = ""; // skip redrawing when nothing changed

    /* ----- load + draw ----- */

    async function load() {
        const res = await api("/api/food");
        if (!res.ok) {
            // Keep showing the old list if we had one; only complain on first load.
            if (!lastResponse) message("Couldn’t load the food list. Try refreshing.");
            return;
        }
        const text = JSON.stringify(res.data);
        if (text === lastResponse) return;
        lastResponse = text;
        draw(res.data);
    }

    function message(text) {
        const p = document.createElement("p");
        p.className = "food__status";
        p.textContent = text;
        board.replaceChildren(p);
    }

    function draw(data) {
        const categories = (data.config && data.config.categories) || {};
        const lists = data.signup_list || {};
        const names = data.names || {};
        const photos = data.photos || {};

        board.replaceChildren(...Object.entries(categories).map(([name, category]) => {
            const items = lists[name] || [];
            const full = items.length >= category.goal;
            const course = cloneTemplate("course-template");

            field(course, "name").textContent = name;

            const count = field(course, "count");
            count.textContent = `${items.length}/${category.goal}`;
            count.classList.toggle("is-full", full);

            field(course, "empty").hidden = items.length > 0;
            field(course, "dishes").replaceChildren(
                ...items.map((item) => drawDish(name, item, names, photos, data.me))
            );

            const add = field(course, "add");
            add.textContent = full ? "Bring one more" : "Sign Up";
            add.addEventListener("click", () => openDialog(name));

            return course;
        }));
    }

    function drawDish(category, item, names, photos, me) {
        const dish = cloneTemplate("dish-template");
        setAvatar(dish.querySelector(".avatar"), photos[item.PersonId]);

        field(dish, "who").textContent = names[item.PersonId] || item.Name || "Someone";
        field(dish, "title").textContent = item.Title;

        const desc = field(dish, "desc");
        desc.textContent = item.Description || "";
        desc.hidden = !item.Description;

        const remove = field(dish, "remove");
        if (me && item.PersonId === me && item.id) {
            remove.addEventListener("click", async () => {
                if (!confirm(`Remove ${item.Title}?`)) return;
                remove.disabled = true;
                const res = await api("/api/food/remove", { category, id: item.id });
                if (!res.ok) {
                    alert(res.error);
                    remove.disabled = false;
                    return;
                }
                load();
            });
        } else {
            remove.parentElement.remove(); // not yours: no Remove button
        }

        return dish;
    }

    /* ----- "Bring something" dialog ----- */

    function openDialog(category) {
        form.reset();
        showError(formError, "");
        form.elements.category.value = category;
        field(form, "category").textContent = category;
        dialog.showModal();
        form.elements.title.focus();
    }

    dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (e) => {
        if (e.target === dialog) dialog.close(); // tap the backdrop to close
    });

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        submit.disabled = true;
        const res = await api("/api/food/add", {
            category: form.elements.category.value,
            title: form.elements.title.value.trim(),
            description: form.elements.description.value.trim(),
        });
        submit.disabled = false;

        if (!res.ok) return showError(formError, res.error);
        dialog.close();
        load();
    });

    /* ----- keep it fresh ----- */

    load();
    setInterval(() => {
        // Don't redraw behind someone who's typing, or in a background tab.
        if (!document.hidden && !dialog.open) load();
    }, REFRESH_EVERY_MS);
    document.addEventListener("visibilitychange", () => {
        if (!document.hidden) load(); // catch up when the tab comes back
    });
})();
