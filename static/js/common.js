/* =========================================================
   Shared helpers, loaded on every page before the page's own script.
   ========================================================= */

/* Pages you can be on without being logged in. On any other page,
   a 401 from the API sends you back to the front page. */
const LOGGED_OUT_PAGES = ["/", "/signup"];

/**
 * Talk to the backend. GET when `body` is left out, POST JSON otherwise.
 * Never throws: always resolves to { ok, status, data, error }.
 *   data  – the parsed JSON reply (or null)
 *   error – a message ready to show the user (null when ok)
 */
async function api(path, body) {
    const options = { headers: { Accept: "application/json" } };
    if (body !== undefined) {
        options.method = "POST";
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    let res;
    try {
        res = await fetch(path, options);
    } catch (_) {
        return { ok: false, status: 0, data: null, error: "Couldn’t reach the server. Check your connection." };
    }

    let data = null;
    try { data = await res.json(); } catch (_) { /* empty or not JSON */ }

    if (res.status === 401 && !LOGGED_OUT_PAGES.includes(location.pathname)) {
        location.href = "/"; // not logged in (or the session ran out)
    }

    if (!res.ok) {
        const error = (data && data.error) || "Something went wrong. Try again.";
        return { ok: false, status: res.status, data, error };
    }
    return { ok: true, status: res.status, data, error: null };
}

/* Find the [data-field="name"] element inside `root`. */
function field(root, name) {
    return root.querySelector(`[data-field="${name}"]`);
}

/* Make a fresh copy of a <template id="..."> from the page. */
function cloneTemplate(id) {
    return document.getElementById(id).content.firstElementChild.cloneNode(true);
}

/* Show (or, with an empty message, hide) an error element. */
function showError(el, message) {
    el.textContent = message || "";
    el.hidden = !message;
}


/* ---------- Profile pictures ---------- */

/* Put a photo in a round .avatar (from the avatar() macro). With no photo,
   or if it fails to load, the sky-and-hills picture stays. */
function setAvatar(avatar, photoUrl) {
    if (!avatar || !photoUrl) return;
    const placeholder = avatar.innerHTML;
    const img = document.createElement("img");
    img.alt = "";
    img.loading = "lazy";
    img.src = photoUrl;
    img.addEventListener("error", () => { avatar.innerHTML = placeholder; });
    avatar.replaceChildren(img);
}


/* ---------- Preferences list ---------- */

/* Build a <dl class="prefs"> from a preferences object.
   Keys are the question text from preferences.json, so they're shown as-is. */
function renderPrefs(prefs, compact = false) {
    const list = document.createElement("dl");
    list.className = compact ? "prefs prefs--compact" : "prefs";

    const entries = Object.entries(prefs || {}).filter(([, value]) => value);
    if (!entries.length) {
        const empty = document.createElement("div");
        empty.className = "prefs__empty";
        empty.textContent = "No preferences yet.";
        list.append(empty);
        return list;
    }

    for (const [key, value] of entries) {
        const row = document.createElement("div");
        const label = document.createElement("dt");
        const text = document.createElement("dd");
        label.textContent = prettyKey(key);
        text.textContent = value;
        row.append(label, text);
        list.append(row);
    }
    return list;
}

/* "Favorite drink?" -> "Favorite drink" (it's followed by a colon or shown as a heading).
   Also tidies old-style keys like "salty_sweet" -> "Salty sweet". */
function prettyKey(key) {
    const words = key.replace(/_/g, " ").replace(/\?\s*$/, "").trim();
    return words.charAt(0).toUpperCase() + words.slice(1);
}
