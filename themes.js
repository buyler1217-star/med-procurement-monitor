(() => {
    const themes = {
        original: '原有界面',
        enterprise: '浪潮式企业风',
        portal: '四川采购门户风'
    };
    const control = document.createElement('label');
    control.className = 'theme-control';
    control.textContent = '界面风格';
    const selector = document.createElement('select');
    selector.setAttribute('aria-label', '界面风格');
    for (const [key, name] of Object.entries(themes)) selector.add(new Option(name, key));
    control.append(selector);
    document.body.append(control);
    let saved;
    try { saved = localStorage.getItem('medical-monitor-theme'); } catch {}
    selector.value = Object.hasOwn(themes, saved) ? saved : 'original';
    document.documentElement.dataset.theme = selector.value;
    selector.addEventListener('change', () => {
        document.documentElement.dataset.theme = selector.value;
        try { localStorage.setItem('medical-monitor-theme', selector.value); } catch {}
    });
})();
