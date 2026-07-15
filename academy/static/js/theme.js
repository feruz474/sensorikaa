// =============================================================================
// theme.js — AI Academy Theme Toggle (Dark / Light Mode)
// Covers: localStorage, cookie sync, system preference listener, flash
// prevention via immediate execution.
// =============================================================================

(function () {
  'use strict';

  // ---------------------------------------------------------------------------
  // CONFIG
  // ---------------------------------------------------------------------------
  var STORAGE_KEY = 'ai-academy-theme';
  var COOKIE_NAME = 'theme';
  var COOKIE_DAYS = 365;
  var DARK_CLASS = 'dark-mode';
  var LIGHT_CLASS = 'light-mode';

  var iconMap = {
    dark: 'fa-sun',
    light: 'fa-moon'
  };

  // ---------------------------------------------------------------------------
  // UTILITY — Cookie read / write
  // ---------------------------------------------------------------------------
  function getCookie(name) {
    var match = document.cookie.match(
      '(?:^|;)\\s*' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*=\\s*([^;]+)'
    );
    return match ? decodeURIComponent(match[1]) : null;
  }

  function setCookie(name, value, days) {
    var expires = '';
    if (days) {
      var date = new Date();
      date.setTime(date.getTime() + days * 24 * 60 * 60 * 1000);
      expires = '; expires=' + date.toUTCString();
    }
    document.cookie =
      name + '=' + encodeURIComponent(value) +
      expires +
      '; path=/; SameSite=Lax';
  }

  // ---------------------------------------------------------------------------
  // RESOLVE THEME — checks localStorage, then cookie, then system pref
  // ---------------------------------------------------------------------------
  function resolveTheme() {
    // 1. localStorage
    var stored = localStorage.getItem(STORAGE_KEY);
    if (stored === 'dark' || stored === 'light') return stored;

    // 2. Cookie (set by Django)
    var cookie = getCookie(COOKIE_NAME);
    if (cookie === 'dark' || cookie === 'light') return cookie;

    // 3. System preference
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      return 'dark';
    }

    return 'light';
  }

  // ---------------------------------------------------------------------------
  // APPLY THEME — sets class, icon, updates stored values
  // ---------------------------------------------------------------------------
  function applyTheme(theme, persist) {
    if (theme !== 'dark' && theme !== 'light') return;

    var body = document.body;

    // Remove both classes, add the active one
    body.classList.remove(DARK_CLASS, LIGHT_CLASS);
    body.classList.add(theme === 'dark' ? DARK_CLASS : LIGHT_CLASS);

    // Update toggle icon
    var icon = document.querySelector('.theme-toggle i, [data-theme-toggle] i, #theme-icon');
    if (icon) {
      icon.className = 'fas ' + iconMap[theme];
    }

    // Update toggle text for accessibility
    var toggle = document.querySelector('.theme-toggle, [data-theme-toggle]');
    if (toggle) {
      toggle.setAttribute('aria-label', 'Switch to ' + (theme === 'dark' ? 'light' : 'dark') + ' mode');
      toggle.setAttribute('title', 'Switch to ' + (theme === 'dark' ? 'light' : 'dark') + ' mode');
    }

    // Persist if needed
    if (persist !== false) {
      localStorage.setItem(STORAGE_KEY, theme);
      setCookie(COOKIE_NAME, theme, COOKIE_DAYS);
    }
  }

  // ---------------------------------------------------------------------------
  // TOGGLE — flip between dark and light
  // ---------------------------------------------------------------------------
  function toggleTheme() {
    var current = document.body.classList.contains(DARK_CLASS) ? 'dark' : 'light';
    var next = current === 'dark' ? 'light' : 'dark';
    applyTheme(next, true);
  }

  // ---------------------------------------------------------------------------
  // IMMEDIATE EXECUTION — prevent flash of wrong theme
  // Runs synchronously before the browser paints the page.
  // This file must be placed in the <head> or loaded with defer="false".
  // ---------------------------------------------------------------------------
  (function preventFlash() {
    var theme = resolveTheme();
    document.body.classList.add(theme === 'dark' ? DARK_CLASS : LIGHT_CLASS);
  })();

  // ---------------------------------------------------------------------------
  // DOM READY — bind toggle handler, set initial icon
  // ---------------------------------------------------------------------------
  document.addEventListener('DOMContentLoaded', function () {
    var toggle = document.querySelector('.theme-toggle, [data-theme-toggle]');

    // Re-apply theme (in case DOM manipulation happened between flash and now)
    var theme = resolveTheme();
    applyTheme(theme, true);

    // Bind click
    if (toggle) {
      toggle.addEventListener('click', function (e) {
        e.preventDefault();
        toggleTheme();
      });
    }

    // -----------------------------------------------------------------------
    // SYSTEM PREFERENCE CHANGE LISTENER
    // -----------------------------------------------------------------------
    var colourSchemeQuery = window.matchMedia('(prefers-color-scheme: dark)');

    if (colourSchemeQuery.addEventListener) {
      colourSchemeQuery.addEventListener('change', function (e) {
        // Only auto-switch if user has NOT made an explicit choice
        var stored = localStorage.getItem(STORAGE_KEY);
        if (stored) return; // User has explicit preference

        applyTheme(e.matches ? 'dark' : 'light', true);
      });
    }
  });

  // ---------------------------------------------------------------------------
  // EXPOSE for other scripts
  // ---------------------------------------------------------------------------
  window.themeManager = {
    getTheme: function () {
      return document.body.classList.contains(DARK_CLASS) ? 'dark' : 'light';
    },
    setTheme: function (theme) {
      applyTheme(theme, true);
    },
    toggle: toggleTheme
  };

})();
