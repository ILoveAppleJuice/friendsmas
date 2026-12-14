/* Home page: load who you got, and reveal them when the globe is tapped. */
(() => {
    const globe = document.getElementById("globe");
    const plate = field(globe, "name");
    const hint = document.getElementById("globe-hint");
    const note = document.getElementById("home-note");
    const reveal = document.getElementById("reveal");

    let person = null; // who you're buying for, once loaded

    api("/api/assignment").then((res) => {
        if (!res.ok) {
            plate.textContent = "Couldn’t load";
            return;
        }
        person = res.data.assignment;
        if (!person) {
            globe.classList.add("globe--waiting");
            plate.textContent = "Not drawn yet";
            note.hidden = false;
            return;
        }
        plate.textContent = "? ? ?";
        hint.hidden = false;
        globe.disabled = false;
    });

    function show() {
        globe.classList.add("is-revealed");
        globe.setAttribute("aria-expanded", "true");
        hint.hidden = true;
        plate.textContent = person.name;
        field(reveal, "title").textContent = `${person.name} would love…`;
        field(reveal, "prefs").replaceChildren(renderPrefs(person.preferences));

        // People reads the #person-<id> and scrolls to that card
        const link = field(reveal, "link");
        link.href = `/people#person-${person.id}`;
        link.textContent = `See ${person.name} on People`;

        reveal.hidden = false;
    }

    // Same length as the `shake` animation on .globe.is-shaking in style.css.
    // (A timer rather than `animationend`, which never fires if the browser
    // pauses animations, e.g. when you switch apps mid-shake.)
    const SHAKE_MS = 900;

    globe.addEventListener("click", () => {
        if (!person || globe.classList.contains("is-revealed") || globe.classList.contains("is-shaking")) return;
        globe.classList.add("is-shaking");
        setTimeout(() => {
            globe.classList.remove("is-shaking");
            show();
        }, SHAKE_MS);
    });
})();
