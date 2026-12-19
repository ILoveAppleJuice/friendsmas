/* Home page: load who you got, and reveal them when the globe is tapped. */
(() => {
    const globe = document.getElementById("globe");
    const plate = globe && field(globe, "name");
    const hint = document.getElementById("globe-hint");
    const note = document.getElementById("home-note");
    const reveal = document.getElementById("reveal");

    let person = null; // who you're buying for, once loaded

    // "Not Ethan? Log out" at the bottom
    const logoutLine = document.querySelector(".home__logout");
    api("/api/me").then((res) => {
        if (res.ok) field(logoutLine, "me").textContent = res.data.data.name;
    });
    document.getElementById("logout").addEventListener("click", async () => {
        await api("/api/logout", {});
        location.href = "/";
    });

    // No globe for people sitting out Secret Santa (home.html leaves it out)
    if (!globe) return;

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
        preloadPhoto();
    });

    /* Load their photo now, behind the frost, so it's ready the moment the
       globe clears. It only goes in the globe once it has loaded fine;
       otherwise the sky scene stays. */
    const globePhoto = globe && globe.querySelector(".globe__photo");
    function preloadPhoto() {
        if (!person.photo) return;
        const img = new Image();
        img.onload = () => {
            globePhoto.setAttribute("href", person.photo);
            if (globe.classList.contains("is-revealed")) globePhoto.removeAttribute("hidden");
        };
        img.src = person.photo;
    }

    function show() {
        globe.classList.add("is-revealed");
        globe.setAttribute("aria-expanded", "true");
        hint.hidden = true;
        if (globePhoto.getAttribute("href")) globePhoto.removeAttribute("hidden"); // SVG has no .hidden (if it's still loading, preloadPhoto shows it)
        plate.textContent = person.name;

        // People reads the #person-<id> and scrolls to their card
        field(reveal, "link").href = `/people#person-${person.id}`;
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
