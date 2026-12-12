// The dated selection and every PDF reference are also readable without JS.
(() => {
    const fr = document.documentElement.lang === 'fr';
    const themeButton = document.querySelector('.theme-toggle');
    function setTheme(dark) {
        const label = dark ? (fr ? 'Clair' : 'Light') : (fr ? 'Sombre' : 'Dark');
        document.body.dataset.theme = dark ? 'dark' : 'light';
        themeButton.querySelector('img').src = 'assets/icons/' + (dark ? 'Sun' : 'Moon') + '.jpg';
        themeButton.querySelector('span').textContent = label;
        themeButton.setAttribute('aria-label', fr ? 'Mode ' + label.toLowerCase() : label + ' mode');
    }
    let initialTheme = 'light';
    try { initialTheme = localStorage.getItem('theme'); } catch { /* Private viewing */ }
    setTheme(initialTheme === 'dark');
    themeButton.addEventListener('click', () => {
        setTheme(document.body.dataset.theme !== 'dark');
        try { localStorage.setItem('theme', document.body.dataset.theme); } catch { /* Optional */ }
    });
    themeButton.hidden = false;

    const filters = document.querySelector('.obs-filter');
    const buttons = filters.querySelectorAll('button');
    const events = document.querySelectorAll('.obs-events li');
    function select(system) {
        buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.filter === system));
        let shown = 0;
        events.forEach(event => {
            event.hidden = system !== 'all' && event.dataset.system !== system;
            if (!event.hidden) shown++;
        });
        filters.querySelector('.obs-count').textContent = fr ?
            shown + ' repères sur ' + events.length :
            shown + ' of ' + events.length + ' entries';
    }
    buttons.forEach(b => b.addEventListener('click', () => select(b.dataset.filter)));
    select('all');
    filters.hidden = false;
})();
