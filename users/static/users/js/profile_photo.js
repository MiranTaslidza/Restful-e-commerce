const photoInput = document.querySelector('[data-profile-photo-input]');
const photoPreview = document.querySelector('[data-profile-photo-preview]');
const photoInitial = document.querySelector('[data-profile-photo-initial]');
const photoClear = document.querySelector('[data-profile-photo-clear]');
const photoStatus = document.querySelector('[data-profile-photo-status]');

if (photoInput && photoPreview && photoInitial && photoStatus) {
    const savedPhoto = photoPreview.getAttribute('src');
    let previewUrl;

    function showPhoto(url) {
        photoPreview.hidden = !url;
        photoInitial.hidden = Boolean(url);
        if (url) {
            photoPreview.src = url;
        } else {
            photoPreview.removeAttribute('src');
        }
    }

    function updatePreview() {
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = undefined;
        }

        const file = photoInput.files[0];
        if (photoClear?.checked) {
            showPhoto(null);
            photoStatus.textContent = 'The current photo will be removed when you save.';
        } else if (file && file.size <= 5 * 1024 * 1024) {
            previewUrl = URL.createObjectURL(file);
            showPhoto(previewUrl);
            photoStatus.textContent = 'Preview only. Save your profile to update the photo.';
        } else {
            showPhoto(savedPhoto);
            photoStatus.textContent = file ? 'Choose an image up to 5 MB.' : '';
        }
    }

    photoInput.addEventListener('change', () => {
        if (photoClear && photoInput.files.length) {
            photoClear.checked = false;
        }
        updatePreview();
    });

    photoClear?.addEventListener('change', () => {
        if (photoClear.checked) {
            photoInput.value = '';
        }
        updatePreview();
    });

    photoPreview.addEventListener('error', () => {
        if (previewUrl && photoPreview.getAttribute('src') === previewUrl) {
            showPhoto(savedPhoto);
            photoStatus.textContent = 'This image cannot be previewed.';
        }
    });

    updatePreview();
}
