(function () {
  const root = document.querySelector('[data-catalog]');
  if (!root) return;

  const sort = root.querySelector('[data-catalog-sort]');
  if (sort) {
    sort.addEventListener('change', function () {
      window.location = this.value;
    });
  }

  const toggle = root.querySelector('[data-filter-toggle]');
  const filters = root.querySelector('[data-filters]');
  if (toggle && filters) {
    const closeEls = filters.querySelectorAll('[data-filter-close]');

    function openFilters() {
      filters.hidden = false;
      toggle.setAttribute('aria-expanded', 'true');
      document.body.style.overflow = 'hidden';
    }

    function closeFilters() {
      filters.hidden = true;
      toggle.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }

    toggle.addEventListener('click', function () {
      if (filters.hidden) openFilters();
      else closeFilters();
    });

    closeEls.forEach(function (el) {
      el.addEventListener('click', closeFilters);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !filters.hidden) closeFilters();
    });
  }

  const grid = root.querySelector('[data-collection-grid]');
  const emptyState = root.querySelector('[data-catalog-empty]');
  const typeChips = root.querySelectorAll('[data-type-filter]');
  const cards = grid
    ? grid.querySelectorAll('[data-product-type], .catalog-grid__item[data-product-type]')
    : [];

  if (!grid || cards.length === 0) return;

  function applyTypeFilter(typeValue) {
    const normalized = (typeValue || '').trim();
    let visible = 0;

    cards.forEach(function (card) {
      const cardType = (card.getAttribute('data-product-type') || '').trim();
      const show = !normalized || cardType === normalized;
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });

    typeChips.forEach(function (chip) {
      const chipType = chip.getAttribute('data-type-filter') || '';
      chip.classList.toggle('is-active', chipType === normalized);
      if (chipType === normalized) {
        chip.setAttribute('aria-current', 'true');
      } else {
        chip.removeAttribute('aria-current');
      }
    });

    const countEl = root.querySelector('[data-catalog-count]');
    if (countEl) countEl.textContent = String(visible);

    const activeLabel = root.querySelector('[data-catalog-active-label]');
    const clearLink = root.querySelector('.catalog-shop__clear');
    const metaSep = root.querySelector('.catalog-shop__sep');
    if (normalized) {
      const activeChip = root.querySelector('[data-type-filter].is-active');
      const labelText =
        (activeChip && activeChip.getAttribute('data-type-label')) || normalized;
      if (activeLabel) {
        activeLabel.textContent = labelText;
        activeLabel.hidden = false;
      }
      if (clearLink) clearLink.hidden = false;
      if (metaSep) metaSep.hidden = false;
    } else {
      if (activeLabel) activeLabel.hidden = true;
      if (clearLink) clearLink.hidden = true;
      if (metaSep) metaSep.hidden = true;
    }

    if (emptyState) {
      emptyState.hidden = visible > 0;
    }

    const baseUrl = root.getAttribute('data-catalog-page-url') || window.location.pathname;
    const params = new URLSearchParams(window.location.search);
    if (normalized) params.set('tipo', normalized);
    else params.delete('tipo');
    const query = params.toString();
    const nextUrl = query ? baseUrl + '?' + query : baseUrl;
    window.history.replaceState({}, '', nextUrl);
  }

  typeChips.forEach(function (chip) {
    chip.addEventListener('click', function (e) {
      e.preventDefault();
      applyTypeFilter(chip.getAttribute('data-type-filter') || '');
    });
  });

  const params = new URLSearchParams(window.location.search);
  const tipo = params.get('tipo');
  if (tipo) {
    const hasMatch = Array.from(cards).some(function (card) {
      return (card.getAttribute('data-product-type') || '').trim() === tipo.trim();
    });
    if (hasMatch) applyTypeFilter(tipo);
  }
})();
