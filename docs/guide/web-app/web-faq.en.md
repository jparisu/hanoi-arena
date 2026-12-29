# FAQ

Common questions about putting a web app online. Each answer links to the page
where the topic is covered in full.

??? question "Do I need to buy a domain or a server?"
    No. [GitHub Pages](../github/pages.md) and
    [Streamlit Community Cloud](streamlit/cloud.md) are both free, both give you
    a public URL, and both are enough for this project. A custom domain is
    optional and changes nothing technically.

??? question "Why is my GitHub Pages site showing a 404?"
    Four usual causes, in the order worth checking: Pages is not enabled
    (**Settings → Pages**); the **Source** is set to a branch that has no site
    in it; the deploy workflow has not run, or failed — look at the **Actions**
    tab; or the site is there but your links are absolute (`/style.css`) and the
    site is served from a subpath (`/your-repo/`). Use relative links. See
    [GitHub Pages](../github/pages.md#when-the-site-does-not-redeploy).

??? question "My page works when I double-click `index.html` but not when published — or the reverse."
    You are comparing `file://` with `http://`, and they are not the same
    environment. `fetch()` is blocked on `file://`, so anything loading JSON or
    HTML partials fails silently. Always test with a real server:
    `python -m http.server -d web 8000`. See
    [HTML, CSS and JavaScript](static-web/html-js.md#running-it-locally).

??? question "I pushed a fix and the published page still shows the old version."
    Either the deploy has not finished — check the **Actions** tab — or your
    browser is caching. Hard-reload (`Ctrl`+`Shift`+`R`), and add
    `{ cache: "no-store" }` to any `fetch()` of a file your workflow updates.

??? question "My Streamlit app resets the board every time I click."
    You are keeping the game in a normal variable. Streamlit re-runs the whole
    script on every interaction, so only `st.session_state` survives. Guard the
    initialisation with `if "state" not in st.session_state:`. See
    [Keeping state between reruns](streamlit/building.md#keeping-state-between-reruns).

??? question "Can I use React, Vue or Svelte?"
    Nothing stops you, but they bring a build step, a `node_modules` and a
    second toolchain into a project whose real language is Python — and none of
    that is what you are assessed on. Plain HTML, CSS and JavaScript scale
    perfectly well to a game UI; this repository's page is about 2,000 lines with
    no JavaScript build step at all.

??? question "Can the page store a person's score and compare it with everybody else's?"
    Not without a server. Every option in this section runs the game either in
    one browser or in one process; there is nothing gathering the results of
    different visitors. The assignment asks for a person to be able to play a
    complete game and for the ranking of the **bots** to be published, and both fit
    comfortably. A personal best can be kept in `localStorage`.

??? question "My deploy works but a fork's pull request cannot publish a preview. Is it broken?"
    No, that is deliberate. A workflow triggered by a fork runs without secrets
    and without write access, because the PR author controls the code it would
    run. Review the change by building it locally instead. See
    [Pull requests cannot deploy](../github/pages.md#pull-requests-cannot-deploy).
