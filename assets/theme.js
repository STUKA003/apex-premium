/**
 * Apex Premium Theme — Core JavaScript
 * Lightweight, no external dependencies
 */
(function () {
  'use strict';

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];

  /* ── Theme init ── */
  document.documentElement.classList.toggle('no-smooth', !window.Shopify?.designMode);

  /* ── Loading screen ── */
  const loadingScreen = $('[data-loading-screen]');
  if (loadingScreen) {
    window.addEventListener('load', () => {
      setTimeout(() => loadingScreen.classList.add('is-hidden'), 400);
    });
  }

  /* ── Dark mode ── */
  const themeToggle = $('[data-theme-toggle]');
  const applyTheme = (mode) => {
    const theme = mode === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('apex-theme', theme);
  };
  const storedTheme = localStorage.getItem('apex-theme');
  if (storedTheme === 'dark' || storedTheme === 'light') applyTheme(storedTheme);
  themeToggle?.addEventListener('click', () => {
    const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    applyTheme(next);
  });

  /* ── Sticky header ── */
  const header = $('[data-header]');
  if (header?.classList.contains('header--sticky')) {
    const onScroll = () => header.classList.toggle('is-scrolled', window.scrollY > 50);
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ── Mobile menu ── */
  const mobileMenu = $('[data-mobile-menu]');
  const menuOpen = $('[data-menu-open]');
  const menuClose = $$('[data-menu-close]');
  menuOpen?.addEventListener('click', () => {
    mobileMenu?.classList.add('is-open');
    document.body.style.overflow = 'hidden';
  });
  menuClose.forEach((btn) =>
    btn.addEventListener('click', () => {
      mobileMenu?.classList.remove('is-open');
      document.body.style.overflow = '';
    })
  );

  /* ── Cart drawer ── */
  const cartDrawer = $('[data-cart-drawer]');
  const openCart = () => {
    cartDrawer?.classList.add('is-open');
    document.body.style.overflow = 'hidden';
    updateFreeShipping();
  };
  const closeCart = () => {
    cartDrawer?.classList.remove('is-open');
    document.body.style.overflow = '';
  };
  $$('[data-cart-open]').forEach((el) => el.addEventListener('click', (e) => {
    e.preventDefault();
    openCart();
  }));
  $$('[data-cart-drawer-close]').forEach((el) => el.addEventListener('click', closeCart));

  /* ── Search modal ── */
  const searchModal = $('[data-search-modal]');
  $('[data-search-open]')?.addEventListener('click', () => {
    searchModal?.classList.add('is-open');
    $('[data-search-input]', searchModal)?.focus();
  });
  $$('[data-search-close]').forEach((el) =>
    el.addEventListener('click', () => searchModal?.classList.remove('is-open'))
  );

  /* ── Scroll reveal (nunca esconder conteúdo acima da dobra por defeito) ── */
  const revealElements = $$('[data-reveal]');
  if (revealElements.length) {
    const revealInView = (el) => {
      const rect = el.getBoundingClientRect();
      return rect.top < window.innerHeight * 0.92 && rect.bottom > 0;
    };
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: '0px 0px 0px 0px' }
    );
    revealElements.forEach((el) => {
      if (revealInView(el)) el.classList.add('is-visible');
      else observer.observe(el);
    });
  }

  /* ── FAQ accordion ── */
  $$('[data-faq-trigger]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const item = btn.closest('[data-faq-item]');
      const wasOpen = item.classList.contains('is-open');
      $$('[data-faq-item]').forEach((i) => i.classList.remove('is-open'));
      if (!wasOpen) item.classList.add('is-open');
    });
  });

  /* ── Free shipping bar ── */
  function updateFreeShipping() {
    const bar = $('[data-free-shipping-bar]');
    if (!bar) return;
    const threshold = parseFloat(bar.dataset.threshold || 100) * 100;
    const subtotal = parseInt(bar.dataset.cartTotal || 0, 10);
    const fill = $('[data-free-shipping-fill]', bar);
    const text = $('[data-free-shipping-text]', bar);
    const pct = Math.min(100, (subtotal / threshold) * 100);
    if (fill) fill.style.width = pct + '%';
    if (text) {
      const remaining = Math.max(0, threshold - subtotal);
      const achievedMsg = bar.dataset.achieved || 'Portes grátis desbloqueados!';
      const remainingMsg = bar.dataset.remaining || 'Faltam {{ amount }} para portes grátis';
      text.textContent =
        subtotal >= threshold
          ? achievedMsg
          : remainingMsg.replace('{{ amount }}', formatMoney(remaining));
    }
  }

  function formatMoney(cents) {
    return Shopify?.formatMoney
      ? Shopify.formatMoney(cents)
      : (cents / 100).toFixed(2);
  }

  /* ── Cart AJAX updates ── */
  async function refreshCart() {
    const res = await fetch('/cart.js');
    const cart = await res.json();
    const countEl = $$('[data-cart-count]');
    countEl.forEach((el) => {
      el.textContent = cart.item_count > 0 ? String(cart.item_count) : '';
    });
    const bar = $('[data-free-shipping-bar]');
    if (bar) bar.dataset.cartTotal = cart.total_price;
    updateFreeShipping();
    return cart;
  }

  $$('[data-quick-add]').forEach((form) => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      await fetch(window.Shopify?.routes?.root + 'cart/add.js' || '/cart/add.js', {
        method: 'POST',
        body: fd,
      });
      await refreshCart();
      openCart();
    });
  });

  /* ── Product gallery ── */
  const gallery = $('[data-product-gallery]');
  if (gallery) {
    const mainImg = $('[data-gallery-main]', gallery);
    $$('[data-gallery-thumb]', gallery).forEach((thumb) => {
      thumb.addEventListener('click', () => {
        $$('[data-gallery-thumb]', gallery).forEach((t) => t.classList.remove('is-active'));
        thumb.classList.add('is-active');
        const src = thumb.dataset.src;
        if (mainImg && src) {
          mainImg.src = src;
          mainImg.srcset = thumb.dataset.srcset || '';
        }
      });
    });
    if (mainImg && gallery.dataset.zoom === 'true') {
      mainImg.addEventListener('click', () => {
        mainImg.style.transform = mainImg.style.transform ? '' : 'scale(1.5)';
        mainImg.style.transition = 'transform 0.3s ease';
        mainImg.style.cursor = mainImg.style.transform ? 'zoom-out' : 'zoom-in';
      });
    }
  }

  /* ── Variant picker ── */
  class VariantPicker extends HTMLElement {
    connectedCallback() {
      this.variants = JSON.parse($('[data-variant-json]', this)?.textContent || '[]');
      this.inputs = $$('[data-option-input]', this);
      this.inputs.forEach((input) =>
        input.addEventListener('change', () => this.updateVariant())
      );
    }
    updateVariant() {
      const options = this.inputs
        .filter((i) => i.checked)
        .map((i) => i.value);
      const variant = this.variants.find((v) =>
        v.options.every((opt, idx) => opt === options[idx])
      );
      if (!variant) return;
      const form = this.closest('form');
      const idInput = form?.querySelector('[name="id"]');
      if (idInput) idInput.value = variant.id;
      const priceEl = $('[data-product-price]');
      if (priceEl && variant.price) {
        priceEl.innerHTML = Shopify?.formatMoney
          ? Shopify.formatMoney(variant.price)
          : (variant.price / 100).toFixed(2);
      }
      const atcBtn = form?.querySelector('[name="add"]');
      if (atcBtn) {
        atcBtn.disabled = !variant.available;
        atcBtn.textContent = variant.available ? atcBtn.dataset.addText || 'Add to cart' : 'Sold out';
      }
      const url = new URL(window.location);
      url.searchParams.set('variant', variant.id);
      window.history.replaceState({}, '', url);
    }
  }
  if (!customElements.get('variant-picker')) {
    customElements.define('variant-picker', VariantPicker);
  }

  /* ── Sticky ATC (mobile) ── */
  const stickyAtc = $('[data-sticky-atc]');
  const productForm = $('[data-product-form]');
  if (stickyAtc && productForm) {
    const obs = new IntersectionObserver(
      ([entry]) => stickyAtc.classList.toggle('is-visible', !entry.isIntersecting),
      { threshold: 0 }
    );
    obs.observe(productForm);
    $('[data-sticky-atc-btn]', stickyAtc)?.addEventListener('click', () => {
      productForm.scrollIntoView({ behavior: 'smooth' });
      $('[name="add"]', productForm)?.focus();
    });
  }

  /* ── Countdown timer ── */
  $$('[data-countdown]').forEach((el) => {
    const end = new Date(el.dataset.end).getTime();
    const tick = () => {
      const diff = Math.max(0, end - Date.now());
      const d = Math.floor(diff / 86400000);
      const h = Math.floor((diff % 86400000) / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      el.innerHTML = `<span>${d}d</span><span>${h}h</span><span>${m}m</span><span>${s}s</span>`;
      if (diff > 0) requestAnimationFrame(tick);
    };
    tick();
  });

  /* ── Cursor effect (optional) ── */
  if (document.body.dataset.cursorEffects === 'true') {
    const dot = document.createElement('div');
    dot.className = 'cursor-dot';
    dot.style.cssText =
      'position:fixed;width:8px;height:8px;background:var(--color-accent);border-radius:50%;pointer-events:none;z-index:9998;transition:transform .15s;mix-blend-mode:difference';
    document.body.appendChild(dot);
    document.addEventListener('mousemove', (e) => {
      dot.style.left = e.clientX - 4 + 'px';
      dot.style.top = e.clientY - 4 + 'px';
    });
  }

  /* Quantity selectors */
  document.addEventListener('click', (e) => {
    const minus = e.target.closest('[data-qty-minus]');
    const plus = e.target.closest('[data-qty-plus]');
    if (!minus && !plus) return;
    const wrap = (minus || plus).closest('[data-quantity-selector]');
    const input = wrap?.querySelector('[data-qty-input]');
    if (!input) return;
    const min = parseInt(input.min, 10) || 0;
    let val = parseInt(input.value, 10) || 1;
    if (minus) val = Math.max(min, val - 1);
    if (plus) val += 1;
    input.value = val;
    input.dispatchEvent(new Event('change', { bubbles: true }));
  });

  /* Init free shipping on load */
  const bar = document.querySelector('[data-free-shipping-bar]');
  if (bar) updateFreeShipping();

  document.addEventListener('cart:refresh', refreshCart);
})();
