// VoyagerKit — shared front-end behaviour
(function () {
    'use strict';

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    function isoDate(d) {
        const local = new Date(d.getTime() - d.getTimezoneOffset() * 60000);
        return local.toISOString().slice(0, 10);
    }

    // ---------- Toasts ----------
    const TOAST_ICONS = {
        success: 'fa-circle-check', error: 'fa-circle-exclamation',
        warning: 'fa-triangle-exclamation', info: 'fa-circle-info'
    };

    function toastHost() {
        let host = document.getElementById('vkToasts');
        if (!host) {
            host = document.createElement('div');
            host.id = 'vkToasts';
            host.className = 'vk-toasts';
            host.setAttribute('aria-live', 'polite');
            document.body.appendChild(host);
        }
        return host;
    }

    function dismissToast(el) {
        if (!el || el.classList.contains('is-leaving')) return;
        el.classList.add('is-leaving');
        el.addEventListener('animationend', () => el.remove(), { once: true });
        if (reduceMotion) el.remove();
    }

    function armToast(el) {
        const isError = el.classList.contains('vk-toast--error');
        let timer = setTimeout(() => dismissToast(el), isError ? 8000 : 4500);
        el.addEventListener('mouseenter', () => clearTimeout(timer));
        el.addEventListener('mouseleave', () => { timer = setTimeout(() => dismissToast(el), 2500); });
        el.querySelector('[data-vk-dismiss]')?.addEventListener('click', () => dismissToast(el));
    }

    function showToast(message, type) {
        const kind = TOAST_ICONS[type] ? type : (type === 'danger' ? 'error' : 'info');
        const el = document.createElement('div');
        el.className = 'vk-toast vk-toast--' + kind;
        el.setAttribute('role', kind === 'error' ? 'alert' : 'status');
        el.innerHTML = '<i class="vk-toast-icon fas ' + TOAST_ICONS[kind] + '"></i><div></div>' +
            '<button type="button" class="btn-close" aria-label="Dismiss" data-vk-dismiss></button>';
        el.querySelector('div').textContent = message;
        toastHost().appendChild(el);
        armToast(el);
        return el;
    }

    // ---------- Date pairs ----------
    // Any form with a start/end date pair keeps end > start and blocks past dates.
    function wireDatePairs(root) {
        const today = isoDate(new Date());
        const pairs = [
            ['[data-vk-date="start"]', '[data-vk-date="end"]'],
            ['#check_in', '#check_out'],
            ['#pickup_date', '#return_date'],
            ['input[name="check_in"]', 'input[name="check_out"]'],
            ['input[name="pickup_date"]', 'input[name="return_date"]']
        ];
        const seen = new Set();
        pairs.forEach(([startSel, endSel]) => {
            root.querySelectorAll(startSel).forEach(start => {
                if (seen.has(start)) return;
                const scope = start.form || start.closest('form, section, .card, body') || document;
                const end = scope.querySelector(endSel);
                if (!end || seen.has(end)) return;
                seen.add(start); seen.add(end);
                if (!start.min) start.min = today;
                if (!end.min) end.min = today;
                const sync = () => {
                    if (!start.value) return;
                    const next = new Date(start.value + 'T00:00:00');
                    next.setDate(next.getDate() + 1);
                    const minEnd = isoDate(next);
                    end.min = minEnd;
                    if (!end.value || end.value < minEnd) end.value = minEnd;
                    end.dispatchEvent(new Event('change', { bubbles: true }));
                };
                start.addEventListener('change', sync);
                if (start.value && end.value && end.value <= start.value) sync();
            });
        });
    }

    // ---------- Forms ----------
    function wireForms() {
        document.querySelectorAll('form.needs-validation').forEach(form => {
            form.setAttribute('novalidate', '');
            form.addEventListener('submit', e => {
                if (!form.checkValidity()) {
                    e.preventDefault();
                    e.stopPropagation();
                    const firstInvalid = form.querySelector(':invalid');
                    firstInvalid?.focus({ preventScroll: true });
                    firstInvalid?.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'center' });
                }
                form.classList.add('was-validated');
            });
        });

        // Busy state on the button that submitted the form. Applied on the submit event
        // (not on click) so the button's name/value still travels with the request.
        document.addEventListener('submit', e => {
            if (e.defaultPrevented) return;
            const form = e.target;
            if (form.method && form.method.toLowerCase() === 'get') return;
            const btn = e.submitter || form.querySelector('button[type="submit"], button:not([type])');
            if (!btn || btn.classList.contains('is-busy')) return;
            btn.classList.add('is-busy');
            btn.setAttribute('aria-busy', 'true');
            // Re-enable if the page is restored from bfcache
            window.addEventListener('pageshow', () => { btn.classList.remove('is-busy'); btn.removeAttribute('aria-busy'); }, { once: true });
        });

        // Password visibility toggles: <button data-vk-reveal="#password">
        document.querySelectorAll('[data-vk-reveal]').forEach(btn => {
            const input = document.querySelector(btn.dataset.vkReveal);
            if (!input) return;
            btn.addEventListener('click', () => {
                const show = input.type === 'password';
                input.type = show ? 'text' : 'password';
                btn.setAttribute('aria-pressed', show);
                btn.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
                const icon = btn.querySelector('i');
                if (icon) { icon.classList.toggle('fa-eye', !show); icon.classList.toggle('fa-eye-slash', show); }
            });
        });
    }

    // ---------- In-page anchors ----------
    function wireAnchors() {
        document.addEventListener('click', e => {
            const a = e.target.closest('a[href^="#"]');
            if (!a || a.hasAttribute('data-bs-toggle')) return;
            const id = a.getAttribute('href').slice(1);
            if (!id) return;               // plain "#" placeholders: leave alone
            const target = document.getElementById(id);
            if (!target) return;
            e.preventDefault();
            target.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
            if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
            target.focus({ preventScroll: true });
            history.replaceState(null, '', '#' + id);
        });
    }

    // ---------- Reveal on scroll ----------
    function wireReveal() {
        const items = document.querySelectorAll('.vk-reveal');
        if (!items.length) return;
        if (reduceMotion || !('IntersectionObserver' in window)) {
            items.forEach(el => el.classList.add('is-visible'));
            return;
        }
        const io = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (!entry.isIntersecting) return;
                const el = entry.target;
                const siblings = Array.from(el.parentElement.children).filter(c => c.classList.contains('vk-reveal'));
                el.style.transitionDelay = Math.min(siblings.indexOf(el), 5) * 50 + 'ms';
                el.classList.add('is-visible');
                io.unobserve(el);
            });
        }, { rootMargin: '0px 0px -40px 0px' });
        items.forEach(el => io.observe(el));
    }

    // ---------- Lazy images (legacy data-src) ----------
    function wireLazy() {
        const imgs = document.querySelectorAll('img[data-src]');
        if (!imgs.length) return;
        const io = new IntersectionObserver(entries => {
            entries.forEach(entry => {
                if (!entry.isIntersecting) return;
                entry.target.src = entry.target.dataset.src;
                io.unobserve(entry.target);
            });
        });
        imgs.forEach(img => io.observe(img));
    }

    // ---------- Broken image fallback ----------
    function wireImageFallback() {
        document.addEventListener('error', e => {
            const img = e.target;
            if (!(img instanceof HTMLImageElement) || img.dataset.vkFailed) return;
            img.dataset.vkFailed = '1';
            const holder = img.closest('.vk-result-media, .vk-gallery');
            if (holder) {
                img.remove();
                if (!holder.querySelector('.vk-media-fallback')) {
                    holder.insertAdjacentHTML('beforeend', '<div class="vk-media-fallback"><i class="fas fa-image"></i></div>');
                }
            }
        }, true);
    }

    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => new bootstrap.Tooltip(el));
        document.querySelectorAll('[data-bs-toggle="popover"]').forEach(el => new bootstrap.Popover(el));
        document.querySelectorAll('.vk-toast').forEach(armToast);
        wireDatePairs(document);
        wireForms();
        wireAnchors();
        wireReveal();
        wireLazy();
        wireImageFallback();
    });

    // ---------- Public helpers ----------
    const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });

    function formatDate(dateString) {
        return new Date(dateString).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
    }

    function formatCurrency(amount) {
        return inr.format(Number(amount) || 0);
    }

    window.VoyagerKit = { formatDate, formatCurrency, showToast, isoDate };
    // Backwards compatibility with older inline scripts
    window.TourismHub = { formatDate, formatCurrency, showNotification: showToast };
})();
