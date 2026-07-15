// =============================================================================
// main.js — AI Academy Main JavaScript
// Covers: preloader, mobile menu, navbar scroll, dropdowns, smooth scroll,
// back-to-top, course filters, pricing toggle, FAQ accordion, testimonial
// carousel, counter animation, form validation, password strength, file upload
// preview, char counter, toast notifications, search, pagination, star rating,
// tabs, modal, clipboard, countdown timers.
// =============================================================================

(function ($) {
  'use strict';

  // ---------------------------------------------------------------------------
  // 1. DOCUMENT READY WRAPPER
  // ---------------------------------------------------------------------------
  $(function () {
    initPreloader();
    initMobileMenu();
    initNavbarScroll();
    initDropdowns();
    initSmoothScroll();
    initBackToTop();
    initCourseFilter();
    initPricingToggle();
    initFaqAccordion();
    initTestimonialCarousel();
    initCounterAnimation();
    initFormValidation();
    initPasswordStrength();
    initFileUploadPreview();
    initCharacterCounter();
    initToastNotifications();
    initSearch();
    initPagination();
    initStarRating();
    initTabs();
    initModal();
    initClipboard();
    initCountdownTimers();
  });

  // ---------------------------------------------------------------------------
  // 2. PRELOADER
  // ---------------------------------------------------------------------------
  function initPreloader() {
    var preloader = $('#preloader');
    if (!preloader.length) return;

    $(window).on('load', function () {
      preloader.fadeOut(400, function () {
        $(this).remove();
      });
    });

    // Fallback: if window.load already fired
    if (document.readyState === 'complete') {
      preloader.fadeOut(400, function () {
        $(this).remove();
      });
    }
  }

  // ---------------------------------------------------------------------------
  // 3. MOBILE MENU TOGGLE
  // ---------------------------------------------------------------------------
  function initMobileMenu() {
    var toggle = $('.navbar-toggler, .hamburger-toggle');
    var menu = $('.navbar-collapse, .mobile-menu');
    var overlay = $('.mobile-menu-overlay');

    if (!toggle.length) return;

    toggle.on('click', function (e) {
      e.stopPropagation();
      toggle.toggleClass('active');
      menu.toggleClass('show');

      if (overlay.length) {
        overlay.toggleClass('visible');
      }

      // Toggle aria
      var expanded = menu.hasClass('show');
      toggle.attr('aria-expanded', expanded);
    });

    // Close on overlay click
    overlay.on('click', function () {
      toggle.removeClass('active');
      menu.removeClass('show');
      overlay.removeClass('visible');
      toggle.attr('aria-expanded', 'false');
    });

    // Close on escape
    $(document).on('keydown', function (e) {
      if (e.which !== 27) return;
      if (!menu.hasClass('show')) return;
      toggle.removeClass('active');
      menu.removeClass('show');
      if (overlay.length) overlay.removeClass('visible');
      toggle.attr('aria-expanded', 'false');
    });

    // Close on link click inside mobile menu
    menu.find('a').on('click', function () {
      if ($(window).width() >= 992) return;
      toggle.removeClass('active');
      menu.removeClass('show');
      if (overlay.length) overlay.removeClass('visible');
      toggle.attr('aria-expanded', 'false');
    });
  }

  // ---------------------------------------------------------------------------
  // 4. NAVBAR SCROLL EFFECT
  // ---------------------------------------------------------------------------
  function initNavbarScroll() {
    var navbar = $('.navbar, .site-header, .main-nav');
    if (!navbar.length) return;

    var shrinkClass = 'navbar-shrink';
    var shadowClass = 'navbar-shadow';

    $(window).on('scroll', function () {
      var scrollTop = $(this).scrollTop();

      if (scrollTop > 50) {
        navbar.addClass(shrinkClass + ' ' + shadowClass);
      } else {
        navbar.removeClass(shrinkClass + ' ' + shadowClass);
      }
    });

    // Trigger once on load
    $(window).trigger('scroll');
  }

  // ---------------------------------------------------------------------------
  // 5. DROPDOWN MENUS
  // ---------------------------------------------------------------------------
  function initDropdowns() {
    // User avatar dropdown, notification dropdown, etc.
    $('.dropdown-toggle, [data-toggle="dropdown"]').each(function () {
      var trigger = $(this);
      var parent = trigger.parent();
      var menu = parent.find('.dropdown-menu');

      if (!menu.length) return;

      trigger.on('click', function (e) {
        e.preventDefault();
        e.stopPropagation();

        // Close sibling dropdowns
        trigger.closest('.dropdown, .btn-group').siblings()
          .find('.dropdown-menu').removeClass('show');

        menu.toggleClass('show');
        trigger.toggleClass('active');
        trigger.attr('aria-expanded', menu.hasClass('show'));
      });
    });

    // Close all dropdowns on document click
    $(document).on('click', function () {
      $('.dropdown-menu.show').removeClass('show');
      $('.dropdown-toggle.active').removeClass('active');
    });

    // Close on escape
    $(document).on('keydown', function (e) {
      if (e.which === 27) {
        $('.dropdown-menu.show').removeClass('show');
        $('.dropdown-toggle.active').removeClass('active');
      }
    });
  }

  // ---------------------------------------------------------------------------
  // 6. SMOOTH SCROLL FOR ANCHOR LINKS
  // ---------------------------------------------------------------------------
  function initSmoothScroll() {
    $(document).on('click', 'a[href^="#"]:not([href="#"])', function (e) {
      var target = $(this.getAttribute('href'));
      if (!target.length) return;

      e.preventDefault();

      var headerOffset = $('.navbar, .site-header').outerHeight() || 0;
      var targetTop = target.offset().top - headerOffset - 15;

      $('html, body').animate(
        { scrollTop: targetTop },
        600,
        'swing'
      );

      // Update URL hash without jumping
      if (history.pushState) {
        history.pushState(null, null, this.getAttribute('href'));
      }
    });
  }

  // ---------------------------------------------------------------------------
  // 7. BACK TO TOP BUTTON
  // ---------------------------------------------------------------------------
  function initBackToTop() {
    var btn = $('#back-to-top, .back-to-top, .scroll-top');
    if (!btn.length) {
      btn = $('<button id="back-to-top" class="btn-back-to-top" aria-label="Back to top"><i class="fas fa-chevron-up"></i></button>');
      $('body').append(btn);
    }

    $(window).on('scroll', function () {
      if ($(this).scrollTop() > 400) {
        btn.addClass('visible');
      } else {
        btn.removeClass('visible');
      }
    });

    btn.on('click', function () {
      $('html, body').animate({ scrollTop: 0 }, 500);
    });
  }

  // ---------------------------------------------------------------------------
  // 8. COURSE FILTER
  // ---------------------------------------------------------------------------
  function initCourseFilter() {
    var filterForm = $('.course-filter-form, [data-filter="course"]');
    if (!filterForm.length) return;

    var filters = filterForm.find('select, input[type="radio"], input[type="checkbox"]');
    var courseCards = $('.course-card, .course-item, [data-course]');
    var activeFilters = {};

    filters.on('change', function () {
      var $this = $(this);
      var name = $this.attr('name') || $this.data('filter');
      var value = $this.val() || '';

      if ($this.is(':checkbox')) {
        if (!$this.is(':checked')) {
          delete activeFilters[name];
        } else {
          activeFilters[name] = value;
        }
      } else {
        activeFilters[name] = value;
      }

      filterCourses(activeFilters, courseCards, filterForm);
    });

    // Reset button
    filterForm.find('[data-reset]').on('click', function () {
      filters.val('').prop('checked', false);
      activeFilters = {};
      courseCards.show();
    });
  }

  function filterCourses(filters, cards, form) {
    cards.each(function () {
      var card = $(this);
      var show = true;

      // Category filter
      var cat = card.data('category') || card.find('[data-category]').data('category') || '';
      if (filters.category && cat.toLowerCase() !== filters.category.toLowerCase()) {
        show = false;
      }

      // Difficulty filter
      var diff = card.data('difficulty') || card.find('[data-difficulty]').data('difficulty') || '';
      if (filters.difficulty && diff.toLowerCase() !== filters.difficulty.toLowerCase()) {
        show = false;
      }

      // Price filter
      var price = parseFloat(card.data('price')) || 0;
      if (filters.price) {
        switch (filters.price) {
          case 'free':
            if (price > 0) show = false;
            break;
          case 'paid':
            if (price <= 0) show = false;
            break;
          case 'under50':
            if (price >= 50) show = false;
            break;
          case 'under100':
            if (price >= 100) show = false;
            break;
        }
      }

      // Search text
      if (filters.search) {
        var searchText = filters.search.toLowerCase();
        var title = card.find('.card-title, h3, h4').first().text().toLowerCase();
        var desc = card.find('.card-text, p').first().text().toLowerCase();
        if (title.indexOf(searchText) === -1 && desc.indexOf(searchText) === -1) {
          show = false;
        }
      }

      card.toggle(show);
    });

    // No results message
    var container = form.data('container') || cards.parent();
    var visible = cards.filter(':visible').length;
    var noResults = container.find('.no-results-message');

    if (visible === 0) {
      if (!noResults.length) {
        noResults = $('<div class="no-results-message text-center py-5"><p>No courses found matching your filters.</p></div>');
        container.append(noResults);
      }
      noResults.show();
    } else {
      noResults.hide();
    }
  }

  // ---------------------------------------------------------------------------
  // 9. PRICING TOGGLE (Monthly / Yearly)
  // ---------------------------------------------------------------------------
  function initPricingToggle() {
    var toggle = $('.pricing-toggle, [data-pricing-toggle]');
    if (!toggle.length) return;

    var monthlyElements = $('.pricing-monthly, [data-period="monthly"]');
    var yearlyElements = $('.pricing-yearly, [data-period="yearly"]');
    var toggleInput = toggle.find('input[type="checkbox"]');
    var labels = toggle.find('.toggle-label, label');

    function updatePricing(isYearly) {
      toggleInput.prop('checked', isYearly);

      if (isYearly) {
        monthlyElements.hide();
        yearlyElements.show();
        labels.removeClass('active').filter('[data-value="yearly"]').addClass('active');
      } else {
        monthlyElements.show();
        yearlyElements.hide();
        labels.removeClass('active').filter('[data-value="monthly"]').addClass('active');
      }
    }

    toggleInput.on('change', function () {
      updatePricing($(this).is(':checked'));
    });

    labels.on('click', function () {
      var isYearly = $(this).data('value') === 'yearly';
      updatePricing(isYearly);
    });

    // Init
    updatePricing(toggleInput.is(':checked'));
  }

  // ---------------------------------------------------------------------------
  // 10. FAQ ACCORDION
  // ---------------------------------------------------------------------------
  function initFaqAccordion() {
    var accordion = $('.faq-accordion, .accordion');
    if (!accordion.length) return;

    accordion.find('.accordion-item, .faq-item').each(function () {
      var item = $(this);
      var header = item.find('.accordion-header, .faq-question, .card-header');
      var body = item.find('.accordion-body, .faq-answer, .card-body');
      var icon = header.find('.accordion-icon, .faq-icon, i.fas.fa-chevron-down, i.fas.fa-plus');

      header.on('click', function () {
        var isActive = item.hasClass('active');

        // Collapse siblings if accordion behavior
        if (accordion.data('behavior') !== 'multiple') {
          accordion.find('.accordion-item.active, .faq-item.active').each(function () {
            $(this).removeClass('active');
            $(this).find('.accordion-body, .faq-answer').slideUp(300);
            $(this).find('.accordion-icon, .faq-icon').css('transform', 'rotate(0deg)');
          });
        }

        if (isActive) {
          item.removeClass('active');
          body.slideUp(300);
          icon.css('transform', 'rotate(0deg)');
        } else {
          item.addClass('active');
          body.slideDown(300);
          icon.css('transform', 'rotate(180deg)');
        }
      });
    });

    // Open first item by default if configured
    if (accordion.data('open-first') !== false) {
      accordion.find('.accordion-item, .faq-item').first().trigger('click');
    }
  }

  // ---------------------------------------------------------------------------
  // 11. TESTIMONIAL CAROUSEL
  // ---------------------------------------------------------------------------
  function initTestimonialCarousel() {
    var carousel = $('.testimonial-carousel, [data-carousel="testimonial"]');
    if (!carousel.length) return;

    var slides = carousel.find('.testimonial-slide, .carousel-item');
    var dotsContainer = carousel.find('.carousel-dots, .testimonial-dots');
    var prevBtn = carousel.find('.carousel-prev, .testimonial-prev');
    var nextBtn = carousel.find('.carousel-next, .testimonial-next');
    var currentIndex = 0;
    var slideCount = slides.length;
    var autoPlayInterval = null;
    var autoPlayDelay = parseInt(carousel.data('interval')) || 5000;
    var autoPlayEnabled = carousel.data('autoplay') !== false;

    if (slideCount === 0) return;

    // Create dots if container exists
    if (dotsContainer.length) {
      dotsContainer.empty();
      for (var i = 0; i < slideCount; i++) {
        dotsContainer.append('<span class="dot" data-index="' + i + '"></span>');
      }
    }

    function goToSlide(index) {
      slides.removeClass('active');
      dotsContainer.find('.dot').removeClass('active');

      currentIndex = (index + slideCount) % slideCount;
      slides.eq(currentIndex).addClass('active');
      dotsContainer.find('.dot').eq(currentIndex).addClass('active');
    }

    function nextSlide() {
      goToSlide(currentIndex + 1);
    }

    function prevSlide() {
      goToSlide(currentIndex - 1);
    }

    function startAutoPlay() {
      if (!autoPlayEnabled) return;
      stopAutoPlay();
      autoPlayInterval = setInterval(nextSlide, autoPlayDelay);
    }

    function stopAutoPlay() {
      if (autoPlayInterval) {
        clearInterval(autoPlayInterval);
        autoPlayInterval = null;
      }
    }

    // Navigation
    nextBtn.on('click', function () {
      nextSlide();
      startAutoPlay();
    });

    prevBtn.on('click', function () {
      prevSlide();
      startAutoPlay();
    });

    // Dot navigation
    dotsContainer.on('click', '.dot', function () {
      goToSlide(parseInt($(this).data('index')));
      startAutoPlay();
    });

    // Pause on hover
    if (autoPlayEnabled) {
      carousel.on('mouseenter', stopAutoPlay);
      carousel.on('mouseleave', startAutoPlay);
    }

    // Init
    goToSlide(0);
    startAutoPlay();
  }

  // ---------------------------------------------------------------------------
  // 12. COUNTER ANIMATION (IntersectionObserver)
  // ---------------------------------------------------------------------------
  function initCounterAnimation() {
    var counters = document.querySelectorAll('.counter, [data-counter]');
    if (!counters.length) return;

    // Polyfill-free IntersectionObserver (modern browsers)
    if (!('IntersectionObserver' in window)) {
      counters.forEach(function (el) {
        el.textContent = el.getAttribute('data-target') || el.textContent;
      });
      return;
    }

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          var el = entry.target;
          var target = parseFloat(el.getAttribute('data-target')) || 0;
          var suffix = el.getAttribute('data-suffix') || '';
          var prefix = el.getAttribute('data-prefix') || '';
          var duration = parseInt(el.getAttribute('data-duration')) || 2000;
          var startTime = null;

          function animate(timestamp) {
            if (!startTime) startTime = timestamp;
            var progress = Math.min((timestamp - startTime) / duration, 1);
            var current = Math.floor(progress * target);
            el.textContent = prefix + current.toLocaleString() + suffix;

            if (progress < 1) {
              requestAnimationFrame(animate);
            } else {
              el.textContent = prefix + target.toLocaleString() + suffix;
            }
          }

          requestAnimationFrame(animate);
          observer.unobserve(el);
        }
      });
    }, { threshold: 0.3 });

    counters.forEach(function (el) {
      observer.observe(el);
    });
  }

  // ---------------------------------------------------------------------------
  // 13. FORM VALIDATION (Bootstrap-like)
  // ---------------------------------------------------------------------------
  function initFormValidation() {
    var forms = document.querySelectorAll('.needs-validation, [data-validate]');
    if (!forms.length) return;

    forms.forEach(function (form) {
      form.addEventListener('submit', function (event) {
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
          showValidationErrors(form);
        }

        form.classList.add('was-validated');
      });
    });

    // Real-time validation on blur
    $('.needs-validation [required], [data-validate] [required]').on('blur', function () {
      validateField($(this));
    });

    $('.needs-validation [required], [data-validate] [required]').on('input', function () {
      var field = $(this);
      if (field.hasClass('is-invalid') || field.hasClass('is-valid')) {
        validateField(field);
      }
    });
  }

  function validateField(field) {
    var formGroup = field.closest('.form-group, .mb-3');
    var feedback = formGroup.find('.invalid-feedback, .error-message');

    if (field[0].checkValidity()) {
      field.removeClass('is-invalid').addClass('is-valid');
      if (feedback.length) feedback.hide();
    } else {
      field.removeClass('is-valid').addClass('is-invalid');
      if (feedback.length) {
        feedback.text(field[0].validationMessage || 'This field is required.');
        feedback.show();
      }
    }
  }

  function showValidationErrors(form) {
    $(form).find(':invalid').each(function () {
      validateField($(this));
    });
  }

  // ---------------------------------------------------------------------------
  // 14. PASSWORD STRENGTH METER
  // ---------------------------------------------------------------------------
  function initPasswordStrength() {
    var passwordInput = $('input[type="password"][data-strength], .password-strength-input');
    if (!passwordInput.length) return;

    var meter = $('.password-strength-meter, [data-strength-meter]');
    if (!meter.length) {
      passwordInput.after(
        '<div class="password-strength-meter mt-2">' +
          '<div class="strength-bar"><div class="strength-bar-fill"></div></div>' +
          '<small class="strength-text text-muted"></small>' +
        '</div>'
      );
      meter = passwordInput.next('.password-strength-meter');
    }

    var barFill = meter.find('.strength-bar-fill');
    var strengthText = meter.find('.strength-text');

    passwordInput.on('input', function () {
      var val = $(this).val();
      var result = calculatePasswordStrength(val);
      var score = result.score;
      var label = result.label;
      var color = result.color;

      barFill.css('width', score + '%').css('background-color', color);
      strengthText.text('Strength: ' + label);
    });
  }

  function calculatePasswordStrength(password) {
    var score = 0;
    var label = '';
    var color = '';

    if (password.length === 0) {
      return { score: 0, label: 'None', color: '#e0e0e0' };
    }

    // Length checks
    if (password.length >= 8) score += 25;
    if (password.length >= 12) score += 10;

    // Character variety
    if (/[a-z]/.test(password)) score += 10;
    if (/[A-Z]/.test(password)) score += 15;
    if (/[0-9]/.test(password)) score += 15;
    if (/[^a-zA-Z0-9]/.test(password)) score += 20;

    // Mix checks
    if (/[a-z]/.test(password) && /[A-Z]/.test(password)) score += 5;

    // Penalize common patterns
    if (/^(password|123456|qwerty|abc123)/i.test(password)) score = Math.min(score, 20);

    score = Math.min(score, 100);

    if (score < 30) { label = 'Weak'; color = '#dc3545'; }
    else if (score < 50) { label = 'Fair'; color = '#ffc107'; }
    else if (score < 75) { label = 'Good'; color = '#17a2b8'; }
    else { label = 'Strong'; color = '#28a745'; }

    return { score: score, label: label, color: color };
  }

  // ---------------------------------------------------------------------------
  // 15. FILE UPLOAD PREVIEW
  // ---------------------------------------------------------------------------
  function initFileUploadPreview() {
    $('input[type="file"][data-preview], .file-upload-preview').on('change', function () {
      var input = this;
      var previewContainer = $(input).data('previewContainer')
        ? $($(input).data('previewContainer'))
        : $(input).closest('.form-group').find('.file-preview, .upload-preview');

      if (!previewContainer.length) {
        previewContainer = $('<div class="file-preview mt-2"></div>');
        $(input).after(previewContainer);
      }

      previewContainer.empty();

      if (!input.files || !input.files.length) return;

      var files = Array.from(input.files);
      var isImage = $(input).data('image-only') !== false;

      files.forEach(function (file) {
        if (isImage && file.type.startsWith('image/')) {
          var reader = new FileReader();
          reader.onload = function (e) {
            var previewEl = $(
              '<div class="preview-item d-inline-block m-1 position-relative">' +
                '<img src="' + e.target.result + '" class="img-thumbnail" style="max-width:150px;max-height:150px" />' +
                '<button type="button" class="btn btn-sm btn-danger remove-preview position-absolute" style="top:0;right:0">&times;</button>' +
              '</div>'
            );
            previewContainer.append(previewEl);

            previewEl.find('.remove-preview').on('click', function () {
              previewEl.remove();
              input.value = '';
            });
          };
          reader.readAsDataURL(file);
        } else {
          previewContainer.append(
            '<div class="preview-item d-inline-block m-1">' +
              '<i class="fas fa-file fa-2x"></i> ' +
              '<span>' + file.name + ' (' + (file.size / 1024).toFixed(1) + ' KB)</span>' +
            '</div>'
          );
        }
      });
    });
  }

  // ---------------------------------------------------------------------------
  // 16. CHARACTER COUNTER FOR TEXTAREAS
  // ---------------------------------------------------------------------------
  function initCharacterCounter() {
    $('textarea[data-max-length], [data-char-counter]').each(function () {
      var textarea = $(this);
      var maxLength = parseInt(textarea.data('maxLength')) || parseInt(textarea.attr('maxlength')) || 500;
      var counter = textarea.next('.char-counter');

      if (!counter.length) {
        counter = $('<small class="char-counter text-muted d-block text-right"></small>');
        textarea.after(counter);
      }

      function updateCounter() {
        var current = textarea.val().length;
        var remaining = maxLength - current;
        counter.text(current + ' / ' + maxLength);

        if (remaining < 20) {
          counter.css('color', '#dc3545');
        } else if (remaining < 50) {
          counter.css('color', '#ffc107');
        } else {
          counter.css('color', 'inherit');
        }
      }

      textarea.on('input', updateCounter);
      textarea.attr('maxlength', maxLength);
      updateCounter();
    });
  }

  // ---------------------------------------------------------------------------
  // 17. TOAST / NOTIFICATION AUTO-HIDE
  // ---------------------------------------------------------------------------
  function initToastNotifications() {
    var toastSelector = '.toast, .notification-toast, [data-toast]';

    $(toastSelector).each(function () {
      var toast = $(this);
      var delay = parseInt(toast.data('delay') || toast.data('autohide-delay')) || 5000;

      if (delay <= 0) return;

      setTimeout(function () {
        toast.fadeOut(300, function () {
          toast.remove();
        });
      }, delay);
    });

    // Dynamic toast creation utility
    window.showToast = function (message, type, delay) {
      type = type || 'info';
      delay = delay || 5000;

      var icons = {
        success: 'fa-check-circle',
        error: 'fa-times-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
      };

      var toastHtml =
        '<div class="toast toast-' + type + ' show" role="alert" data-delay="' + delay + '">' +
          '<div class="toast-body">' +
            '<i class="fas ' + (icons[type] || icons.info) + ' mr-2"></i> ' +
            message +
            '<button type="button" class="close ml-2" data-dismiss="toast">&times;</button>' +
          '</div>' +
        '</div>';

      var toastEl = $(toastHtml).appendTo('.toast-container, body');
      toastEl.find('[data-dismiss="toast"]').on('click', function () {
        toastEl.fadeOut(300, function () { toastEl.remove(); });
      });

      if (delay > 0) {
        setTimeout(function () {
          toastEl.fadeOut(300, function () { toastEl.remove(); });
        }, delay);
      }
    };

    // Dismiss on click
    $(document).on('click', '[data-dismiss="toast"]', function () {
      $(this).closest('.toast').fadeOut(300, function () {
        $(this).remove();
      });
    });
  }

  // ---------------------------------------------------------------------------
  // 18. SEARCH (Filter lists / tables)
  // ---------------------------------------------------------------------------
  function initSearch() {
    $('[data-search]').on('keyup', function () {
      var input = $(this);
      var target = input.data('search');
      var container = target ? $(target) : input.closest('.search-container').find('.search-target');
      var items = container.find('li, tr, .search-item');
      var query = input.val().toLowerCase().trim();

      items.each(function () {
        var text = $(this).text().toLowerCase();
        $(this).toggle(text.indexOf(query) !== -1);
      });
    });
  }

  // ---------------------------------------------------------------------------
  // 19. PAGINATION
  // ---------------------------------------------------------------------------
  function initPagination() {
    var pagination = $('.pagination, [data-pagination]');
    if (!pagination.length) return;

    pagination.on('click', '.page-link, [data-page]', function (e) {
      e.preventDefault();
      var link = $(this);
      var page = parseInt(link.data('page')) || parseInt(link.attr('data-page')) || 1;
      var container = link.closest('[data-pagination]').data('container')
        || '#' + link.closest('[data-pagination]').attr('id') + '-items';
      var itemsPerPage = parseInt(link.closest('[data-pagination]').data('per-page')) || 10;

      pagination.find('.page-item').removeClass('active');
      link.closest('.page-item').addClass('active');

      // Trigger custom event for page change
      $(document).trigger('pageChanged', [page, container, itemsPerPage]);
    });
  }

  // ---------------------------------------------------------------------------
  // 20. STAR RATING DISPLAY
  // ---------------------------------------------------------------------------
  function initStarRating() {
    $('[data-star-rating]').each(function () {
      var el = $(this);
      var rating = parseFloat(el.data('starRating')) || 0;
      var maxRating = parseInt(el.data('maxRating')) || 5;
      var showValue = el.data('showValue') !== false;
      var stars = generateStars(rating, maxRating);

      if (showValue) {
        stars += ' <span class="rating-value ml-1">(' + rating.toFixed(1) + ')</span>';
      }

      el.html(stars);
    });
  }

  function generateStars(rating, max) {
    var full = Math.floor(rating);
    var half = rating - full >= 0.5 ? 1 : 0;
    var empty = max - full - half;
    var html = '';

    for (var i = 0; i < full; i++) {
      html += '<i class="fas fa-star text-warning"></i>';
    }
    if (half) {
      html += '<i class="fas fa-star-half-alt text-warning"></i>';
    }
    for (var j = 0; j < empty; j++) {
      html += '<i class="far fa-star text-muted"></i>';
    }

    return html;
  }

  // ---------------------------------------------------------------------------
  // 21. TABS
  // ---------------------------------------------------------------------------
  function initTabs() {
    $('[data-tabs], .tabs, .nav-tabs').each(function () {
      var tabsContainer = $(this);
      var tabLinks = tabsContainer.find('[data-toggle="tab"], [data-tab]');

      tabLinks.on('click', function (e) {
        e.preventDefault();
        var link = $(this);
        var targetId = link.data('tab') || link.attr('href');
        var target = $(targetId);

        if (!target.length) return;

        // Deactivate siblings
        link.closest('ul, .nav').find('li, .nav-item').removeClass('active');
        link.closest('.nav-link, li, .nav-item').addClass('active');

        // Hide all tab panes for this container
        var paneContainer = target.closest('.tab-content');
        paneContainer.find('.tab-pane').removeClass('show active');

        // Show target
        target.addClass('show active');
      });
    });

    // Activate first tab by default
    $('[data-tabs] .nav-item:first-child .nav-link, .tabs .nav-item:first-child .nav-link').trigger('click');
  }

  // ---------------------------------------------------------------------------
  // 22. MODAL OPEN / CLOSE
  // ---------------------------------------------------------------------------
  function initModal() {
    // Open modals
    $(document).on('click', '[data-toggle="modal"]', function (e) {
      e.preventDefault();
      var targetSelector = $(this).data('target');
      var modal = $(targetSelector);

      if (!modal.length) return;

      modal.addClass('show');
      modal.css('display', 'block');
      $('body').addClass('modal-open');

      // Create backdrop
      if (!modal.find('.modal-backdrop').length) {
        var backdrop = $('<div class="modal-backdrop fade show"></div>');
        $('body').append(backdrop);

        backdrop.on('click', function () {
          closeModal(modal);
        });
      }
    });

    // Close on X button
    $(document).on('click', '.modal [data-dismiss="modal"], .modal .close, .modal .btn-close', function () {
      closeModal($(this).closest('.modal'));
    });

    // Close on escape
    $(document).on('keydown', function (e) {
      if (e.which === 27) {
        $('.modal.show').each(function () {
          closeModal($(this));
        });
      }
    });
  }

  function closeModal(modal) {
    modal.removeClass('show');
    modal.css('display', 'none');
    $('body').removeClass('modal-open');
    $('.modal-backdrop').remove();
  }

  // ---------------------------------------------------------------------------
  // 23. COPY TO CLIPBOARD
  // ---------------------------------------------------------------------------
  function initClipboard() {
    $(document).on('click', '[data-clipboard], .btn-copy', function () {
      var btn = $(this);
      var textToCopy = btn.data('clipboard') || btn.data('copy') || '';
      var sourceSelector = btn.data('clipboardTarget') || btn.data('target');
      var sourceEl = sourceSelector ? $(sourceSelector) : null;

      if (sourceEl && sourceEl.length) {
        textToCopy = sourceEl.is('input, textarea')
          ? sourceEl.val()
          : sourceEl.text();
      }

      if (!textToCopy) return;

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(textToCopy).then(function () {
          showCopyFeedback(btn);
        });
      } else {
        // Fallback
        var textarea = $('<textarea style="position:fixed;left:-9999px">');
        textarea.val(textToCopy);
        $('body').append(textarea);
        textarea.select();
        document.execCommand('copy');
        textarea.remove();
        showCopyFeedback(btn);
      }
    });
  }

  function showCopyFeedback(btn) {
    var originalText = btn.html();
    btn.html('<i class="fas fa-check"></i> Copied!');
    btn.addClass('btn-copied');

    setTimeout(function () {
      btn.html(originalText);
      btn.removeClass('btn-copied');
    }, 2000);
  }

  // ---------------------------------------------------------------------------
  // 24. COUNTDOWN TIMERS
  // ---------------------------------------------------------------------------
  function initCountdownTimers() {
    $('[data-countdown], .countdown-timer').each(function () {
      var el = $(this);
      var targetDate = el.data('countdown') || el.data('target') || el.text().trim();

      if (!targetDate) return;

      var targetMs = new Date(targetDate).getTime();
      if (isNaN(targetMs)) return;

      var template = el.data('template') || '{d}d {h}h {m}m {s}s';

      function tick() {
        var now = new Date().getTime();
        var diff = Math.max(0, targetMs - now);

        if (diff <= 0) {
          el.html(el.data('expiredText') || 'Expired');
          return;
        }

        var days = Math.floor(diff / (1000 * 60 * 60 * 24));
        var hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        var minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        var seconds = Math.floor((diff % (1000 * 60)) / 1000);

        var output = template
          .replace(/\{d\}/g, String(days).padStart(2, '0'))
          .replace(/\{h\}/g, String(hours).padStart(2, '0'))
          .replace(/\{m\}/g, String(minutes).padStart(2, '0'))
          .replace(/\{s\}/g, String(seconds).padStart(2, '0'));

        el.html(output);
      }

      tick();
      setInterval(tick, 1000);
    });
  }

})(typeof jQuery !== 'undefined' ? jQuery : null);
