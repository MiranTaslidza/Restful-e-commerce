const list = document.getElementById('scroll');

let loading = false;

async function infiniteScroll() {

    if (!list || loading || !list.dataset.nextPage) return;

    if (list.getBoundingClientRect().bottom > window.innerHeight + 150) return;

    loading = true;

    try {
        const url = new URL(window.location.href);
        url.searchParams.set('page', list.dataset.nextPage);

        const response = await fetch(url);

        if (!response.ok) throw new Error('Loading failed');

        const html = await response.text();
        const doc = new DOMParser().parseFromString(html, 'text/html');
        const nextList = doc.getElementById('scroll');

        if (!nextList) throw new Error('Invalid response');

        list.insertAdjacentHTML('beforeend', nextList.innerHTML);
        list.dataset.nextPage = nextList.dataset.nextPage || '';

    } catch (error) {
        console.error(error);
    } finally {
        loading = false;
    }
}

window.addEventListener('scroll', infiniteScroll, { passive: true });

infiniteScroll();