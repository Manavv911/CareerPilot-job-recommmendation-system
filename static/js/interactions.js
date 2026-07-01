/**
 * interactions.js – 3D tilt, glow-follow, ripple & interactive effects
 * Vanilla JS, no dependencies. Enhanced for dark vibrant theme.
 */

(function () {
  'use strict';

  /* ───────────────────────────────────────────
     1.  3D TILT ON CARDS
     Mouse-tracking perspective tilt with dynamic neon shadow
     ─────────────────────────────────────────── */
  const TILT_MAX = 10;          // max degrees
  const TILT_SCALE = 1.03;     // slight scale-up on hover
  const TILT_SPEED = 500;      // ms transition for leave reset

  function applyTilt(card) {
    card.addEventListener('mouseenter', function () {
      card.style.transition = 'transform 0.08s ease-out';
    });

    card.addEventListener('mousemove', function (e) {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;

      // normalise to -1 … 1
      const rotateY = ((x - centerX) / centerX) * TILT_MAX;
      const rotateX = ((centerY - y) / centerY) * TILT_MAX;

      card.style.transform =
        `perspective(800px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(${TILT_SCALE},${TILT_SCALE},${TILT_SCALE})`;

      // Dynamic neon shadow based on tilt direction
      const shadowX = -rotateY * 1.5;
      const shadowY = rotateX * 1.5;
      card.style.boxShadow =
        `${shadowX}px ${shadowY}px 30px rgba(234, 120, 30, 0.10), ` +
        `${shadowX * 0.5}px ${shadowY * 0.5}px 15px rgba(245, 158, 11, 0.06), ` +
        `0 0 40px rgba(234, 120, 30, 0.05)`;

      // Dynamic shine highlight
      const shine = card.querySelector('.card-shine');
      if (shine) {
        shine.style.background =
          `radial-gradient(circle at ${x}px ${y}px, rgba(234, 120, 30, 0.06) 0%, rgba(245, 158, 11, 0.03) 30%, transparent 60%)`;
      }

      // Move glow-follow element
      const glow = card.querySelector('.glow-follow');
      if (glow) {
        glow.style.left = x + 'px';
        glow.style.top = y + 'px';
      }
    });

    card.addEventListener('mouseleave', function () {
      card.style.transition = `transform ${TILT_SPEED}ms cubic-bezier(.25,.46,.45,.94), box-shadow ${TILT_SPEED}ms ease`;
      card.style.transform = 'perspective(800px) rotateX(0) rotateY(0) scale3d(1,1,1)';
      card.style.boxShadow = '';

      const shine = card.querySelector('.card-shine');
      if (shine) shine.style.background = 'transparent';

      const glow = card.querySelector('.glow-follow');
      if (glow) glow.style.opacity = '0';
    });
  }

  /* ───────────────────────────────────────────
     2.  INJECT SHINE + GLOW OVERLAYS INTO CARDS
     ─────────────────────────────────────────── */
  function injectOverlays(card) {
    card.style.position = 'relative';
    card.style.overflow = 'hidden';

    // Hex grid micro-pattern (reveals on hover)
    const hex = document.createElement('div');
    hex.className = 'hex-pattern';
    hex.setAttribute('aria-hidden', 'true');
    card.appendChild(hex);

    // Shine layer
    const shine = document.createElement('div');
    shine.className = 'card-shine';
    card.appendChild(shine);

    // Glow-follow layer
    const glow = document.createElement('div');
    glow.className = 'glow-follow';
    card.appendChild(glow);
  }

  /* ───────────────────────────────────────────
     3.  PARALLAX DEPTH ON HERO
     Subtle mouse-driven layer shift with 3D depth
     ─────────────────────────────────────────── */
  function heroParallax() {
    const hero = document.querySelector('.hero');
    if (!hero) return;

    const content = hero.querySelector('.container');
    if (!content) return;

    hero.addEventListener('mousemove', function (e) {
      const rect = hero.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;   // -0.5 … 0.5
      const y = (e.clientY - rect.top) / rect.height - 0.5;

      content.style.transform =
        `perspective(1200px) rotateY(${x * 4}deg) rotateX(${-y * 4}deg) translateZ(15px)`;
    });

    hero.addEventListener('mouseleave', function () {
      content.style.transition = 'transform 0.6s ease';
      content.style.transform = 'perspective(1200px) rotateY(0) rotateX(0) translateZ(0)';
      setTimeout(() => { content.style.transition = 'transform 0.08s ease-out'; }, 600);
    });

    content.style.transition = 'transform 0.08s ease-out';
  }

  /* ───────────────────────────────────────────
     4.  STAGGERED ENTRANCE (intersection observer)
     Cards fly in with 3D rotation + scale
     ─────────────────────────────────────────── */
  function scrollReveal() {
    const items = document.querySelectorAll('.theme-panel, .search-bar, .admin-header, .profile-prompt');
    if (!items.length) return;

    // Start hidden with 3D transform
    items.forEach((el, i) => {
      el.style.opacity = '0';
      el.style.transform = 'perspective(800px) translateY(40px) rotateX(6deg) scale(0.96)';
      el.style.transition = `opacity 0.6s cubic-bezier(.23,1,.32,1) ${i * 0.07}s, transform 0.6s cubic-bezier(.23,1,.32,1) ${i * 0.07}s`;
    });

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'perspective(800px) translateY(0) rotateX(0) scale(1)';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });

    items.forEach(el => observer.observe(el));
  }

  /* ───────────────────────────────────────────
     5.  MAGNETIC BUTTONS
     Buttons follow cursor with intensifying glow
     ─────────────────────────────────────────── */
  function magneticButtons() {
    const btns = document.querySelectorAll('.btn-secondary-action');
    btns.forEach(btn => {
      btn.addEventListener('mousemove', function (e) {
        const rect = btn.getBoundingClientRect();
        const x = e.clientX - rect.left - rect.width / 2;
        const y = e.clientY - rect.top - rect.height / 2;
        btn.style.transform = `translate(${x * 0.2}px, ${y * 0.2}px)`;
        btn.style.boxShadow = `0 6px 25px rgba(234, 120, 30, 0.35), 0 0 40px rgba(234, 120, 30, 0.12)`;
      });
      btn.addEventListener('mouseleave', function () {
        btn.style.transition = 'transform 0.4s cubic-bezier(.23,1,.32,1), box-shadow 0.4s ease';
        btn.style.transform = 'translate(0, 0)';
        btn.style.boxShadow = '';
        setTimeout(() => { btn.style.transition = ''; }, 400);
      });
    });
  }

  /* ───────────────────────────────────────────
     6.  COUNTER ANIMATION with neon glow pulse
     ─────────────────────────────────────────── */
  function animateCounters() {
    const nums = document.querySelectorAll('.stat-number');
    if (!nums.length) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const text = el.textContent.trim();
        const match = text.match(/^(\d+)/);
        if (!match) return;

        const target = parseInt(match[1], 10);
        const suffix = text.replace(/^\d+/, '');
        let current = 0;
        const step = Math.max(1, Math.floor(target / 40));
        const interval = setInterval(() => {
          current += step;
          if (current >= target) {
            current = target;
            clearInterval(interval);
            // Pulse glow on completion
            el.style.textShadow = '0 0 20px rgba(234, 120, 30, 0.3)';
            setTimeout(() => { el.style.textShadow = ''; }, 800);
          }
          el.textContent = current + suffix;
        }, 20);

        observer.unobserve(el);
      });
    }, { threshold: 0.5 });

    nums.forEach(el => observer.observe(el));
  }

  /* ───────────────────────────────────────────
     7.  RIPPLE EFFECT ON BUTTONS
     Material-style click ripple
     ─────────────────────────────────────────── */
  function initRipples() {
    document.addEventListener('click', function (e) {
      const btn = e.target.closest('.btn-secondary-action, .btn-glass, .btn-danger-custom');
      if (!btn) return;

      // Add container class
      btn.style.position = 'relative';
      btn.style.overflow = 'hidden';

      const rect = btn.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const size = Math.max(rect.width, rect.height) * 2;

      const ripple = document.createElement('span');
      ripple.className = 'ripple';
      ripple.style.width = size + 'px';
      ripple.style.height = size + 'px';
      ripple.style.left = (x - size / 2) + 'px';
      ripple.style.top = (y - size / 2) + 'px';

      btn.appendChild(ripple);

      ripple.addEventListener('animationend', function () {
        ripple.remove();
      });
    });
  }

  /* ───────────────────────────────────────────
     8.  NAVBAR SCROLL EFFECT
     Intensify glass effect on scroll
     ─────────────────────────────────────────── */
  function navbarScroll() {
    const nav = document.querySelector('.navbar-custom');
    if (!nav) return;

    let ticking = false;
    window.addEventListener('scroll', function () {
      if (!ticking) {
        requestAnimationFrame(function () {
          if (window.scrollY > 50) {
            nav.style.background = 'rgba(239, 232, 220, 0.95)';
            nav.style.boxShadow = '0 4px 30px rgba(120, 80, 30, 0.08), 0 0 40px rgba(234, 120, 30, 0.03)';
          } else {
            nav.style.background = 'rgba(245, 240, 232, 0.85)';
            nav.style.boxShadow = '0 1px 30px rgba(234, 120, 30, 0.06)';
          }
          ticking = false;
        });
        ticking = true;
      }
    });
  }

  /* ───────────────────────────────────────────
     9.  SMOOTH REVEAL FOR HERO ELEMENTS
     ─────────────────────────────────────────── */
  function heroReveal() {
    const hero = document.querySelector('.hero');
    if (!hero) return;

    const title = hero.querySelector('.hero-title, h1');
    const subtitle = hero.querySelector('.hero-subtitle');
    const btns = hero.querySelector('.d-flex');
    const stats = hero.querySelector('.hero-stats');

    const elements = [title, subtitle, btns, stats].filter(Boolean);
    elements.forEach((el, i) => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(30px)';
      el.style.transition = `opacity 0.7s ease ${0.15 + i * 0.15}s, transform 0.7s ease ${0.15 + i * 0.15}s`;
    });

    // Trigger after small delay to ensure styles are applied
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        elements.forEach(el => {
          el.style.opacity = '1';
          el.style.transform = 'translateY(0)';
        });
      });
    });
  }

  /* ───────────────────────────────────────────
     INIT
     ─────────────────────────────────────────── */
  document.addEventListener('DOMContentLoaded', function () {
    // 3D tilt + overlays on all cards
    document.querySelectorAll('.theme-panel').forEach(card => {
      injectOverlays(card);
      applyTilt(card);
    });

    heroParallax();
    heroReveal();
    scrollReveal();
    magneticButtons();
    animateCounters();
    initRipples();
    navbarScroll();
  });
})();
