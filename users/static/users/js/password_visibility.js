for (const input of document.querySelectorAll('input[type="password"]')) {
    const wrapper = document.createElement('div');
    wrapper.className = 'password-visibility';

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'password-visibility__button';
    button.setAttribute('aria-label', `Show ${input.labels[0]?.textContent.trim().toLowerCase() || 'password'}`);
    button.setAttribute('aria-pressed', 'false');
    if (input.id) {
        button.setAttribute('aria-controls', input.id);
    }

    const icon = document.createElement('span');
    icon.className = 'password-visibility__icon';
    icon.setAttribute('aria-hidden', 'true');
    button.append(icon);

    input.classList.add('password-visibility__input');
    input.before(wrapper);
    wrapper.append(input, button);

    button.addEventListener('click', () => {
        const visible = input.type === 'password';
        input.type = visible ? 'text' : 'password';
        button.setAttribute('aria-pressed', String(visible));
    });
}
