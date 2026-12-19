/* People page: one card per person with their preferences. */
(() => {
    const list = document.getElementById("people-list");
    // Off in a White Elephant year (SECRET_SANTA in _macros.html): no preferences shown
    const santaYear = list.dataset.santa === "on";

    function message(text) {
        const p = document.createElement("p");
        p.className = "empty";
        p.textContent = text;
        list.replaceChildren(p);
    }

    api("/api/people").then((res) => {
        if (!res.ok) return message("Couldn’t load everyone. Try refreshing.");

        const { people = [], me } = res.data;
        if (!people.length) return message("Nobody has signed up yet.");

        list.replaceChildren(...people.map((person) => {
            const card = cloneTemplate("person-template");
            card.id = `person-${person.id}`; // so /people#person-<id> can find it
            setAvatar(card.querySelector(".avatar"), person.photo);
            field(card, "name").textContent = person.name;
            field(card, "you").hidden = person.id !== me;
            const sittingOut = person.ss_participant === false;
            if (!santaYear) return card;
            if (!sittingOut) field(card, "prefs").replaceChildren(renderPrefs(person.preferences, true));
            field(card, "note").hidden = !sittingOut;
            return card;
        }));

        scrollToLinkedPerson();
    });

    /* Coming from the home page's "See … on People" button, the URL ends in
       #person-<id>. The browser can't jump there on its own because the cards
       didn't exist yet when the page loaded, so do it now and flash the card. */
    function scrollToLinkedPerson() {
        if (!location.hash.startsWith("#person-")) return;
        const card = document.getElementById(location.hash.slice(1));
        if (!card) return;
        card.scrollIntoView({ block: "center" }); // instant, like a normal link to a spot on a page
        card.classList.add("is-highlighted");
        setTimeout(() => card.classList.remove("is-highlighted"), 2500);
    }
})();
