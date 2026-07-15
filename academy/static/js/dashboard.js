// =============================================================================
// dashboard.js — AI Academy Dashboard (Vanilla JS, no jQuery dependency)
// Covers: sidebar toggle, nav highlighting, notification polling, mark-as-read,
// chart.js init (pie/bar/line), calendar, datatable-like (search/sort/columns),
// inline editing, bulk actions, confirm dialogs, file upload drag & drop,
// attendance marking, quiz timer, dynamic forms, AJAX submissions,
// live search with debounce.
// =============================================================================

(function () {
  'use strict';

  // ===========================================================================
  // UTILITY HELPERS
  // ===========================================================================
  var utils = {
    qs: function (sel, ctx) { return (ctx || document).querySelector(sel); },
    qsa: function (sel, ctx) { return (ctx || document).querySelectorAll(sel); },
    on: function (el, evt, fn) {
      if (el) el.addEventListener(evt, fn);
    },
    delegate: function (parent, selector, event, handler) {
      utils.on(parent, event, function (e) {
        var target = e.target.closest(selector);
        if (target) handler.call(target, e, target);
      });
    },
    getData: function (el, key) { return el ? el.getAttribute('data-' + key) : null; },
    setData: function (el, key, val) { if (el) el.setAttribute('data-' + key, val); },
    ajax: function (opts) {
      var xhr = new XMLHttpRequest();
      xhr.open(opts.method || 'GET', opts.url, true);
      xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
      if (opts.contentType) {
        xhr.setRequestHeader('Content-Type', opts.contentType);
      }
      if (opts.headers) {
        Object.keys(opts.headers).forEach(function (k) {
          xhr.setRequestHeader(k, opts.headers[k]);
        });
      }
      if (opts.csrf !== false) {
        var csrf = utils.getCSRF();
        if (csrf) xhr.setRequestHeader('X-CSRFToken', csrf);
      }
      xhr.onreadystatechange = function () {
        if (xhr.readyState !== 4) return;
        if (xhr.status >= 200 && xhr.status < 300) {
          if (opts.success) opts.success(xhr.responseText, xhr);
        } else {
          if (opts.error) opts.error(xhr.status, xhr.statusText, xhr);
        }
        if (opts.complete) opts.complete(xhr);
      };
      xhr.send(opts.data || null);
    },
    getCSRF: function () {
      var meta = document.querySelector('meta[name="csrf-token"]');
      if (meta) return meta.getAttribute('content');
      var cookie = document.cookie.match(/csrftoken=([^;]+)/);
      return cookie ? cookie[1] : null;
    },
    debounce: function (fn, delay) {
      var timer = null;
      return function () {
        var ctx = this, args = arguments;
        clearTimeout(timer);
        timer = setTimeout(function () { fn.apply(ctx, args); }, delay);
      };
    },
    sanitize: function (str) {
      var div = document.createElement('div');
      div.appendChild(document.createTextNode(str));
      return div.innerHTML;
    }
  };

  // ===========================================================================
  // 1. SIDEBAR TOGGLE
  // ===========================================================================
  function initSidebar() {
    var toggle = utils.qs('[data-sidebar-toggle], .sidebar-toggle');
    var sidebar = utils.qs('.sidebar, .dashboard-sidebar');
    var overlay = utils.qs('.sidebar-overlay');
    var body = document.body;

    if (!toggle || !sidebar) return;

    utils.on(toggle, 'click', function (e) {
      e.stopPropagation();
      sidebar.classList.toggle('collapsed');
      body.classList.toggle('sidebar-open');
      if (overlay) overlay.classList.toggle('visible');
    });

    // Close on overlay click (mobile)
    if (overlay) {
      utils.on(overlay, 'click', function () {
        sidebar.classList.remove('collapsed');
        body.classList.remove('sidebar-open');
        overlay.classList.remove('visible');
      });
    }

    // Close on escape
    utils.on(document, 'keydown', function (e) {
      if (e.key === 'Escape' && sidebar.classList.contains('collapsed')) {
        sidebar.classList.remove('collapsed');
        body.classList.remove('sidebar-open');
        if (overlay) overlay.classList.remove('visible');
      }
    });

    // Auto-collapse on small screens
    function handleResize() {
      if (window.innerWidth < 768) {
        sidebar.classList.add('collapsed');
      } else {
        sidebar.classList.remove('collapsed');
        body.classList.remove('sidebar-open');
        if (overlay) overlay.classList.remove('visible');
      }
    }

    window.addEventListener('resize', utils.debounce(handleResize, 150));
    handleResize();
  }

  // ===========================================================================
  // 2. ACTIVE NAV HIGHLIGHTING (click handler enhancement)
  // ===========================================================================
  function initNavHighlight() {
    utils.delegate(document, '.sidebar a, .dashboard-nav a', 'click', function (e) {
      var parent = this.closest('li');
      if (!parent) return;

      // Remove active from siblings
      var siblings = parent.parentElement.querySelectorAll('li');
      siblings.forEach(function (s) { s.classList.remove('active'); });
      parent.classList.add('active');
    });
  }

  // ===========================================================================
  // 3. NOTIFICATION POLLING (every 30s)
  // ===========================================================================
  function initNotificationPolling() {
    var badge = utils.qs('.notification-badge, [data-notification-badge]');
    var pollUrl = utils.getData(document.body, 'notification-poll-url')
      || utils.getData(document.documentElement, 'notification-poll-url')
      || '/notifications/api/unread-count/';
    var interval = parseInt(utils.getData(document.body, 'poll-interval')) || 30000;

    if (!badge) return;

    function fetchUnread() {
      utils.ajax({
        url: pollUrl,
        method: 'GET',
        success: function (resp) {
          try {
            var data = JSON.parse(resp);
            var count = parseInt(data.count) || 0;
            badge.textContent = count > 99 ? '99+' : count;
            badge.style.display = count > 0 ? 'inline' : 'none';
          } catch (_) {}
        }
      });
    }

    fetchUnread();
    setInterval(fetchUnread, interval);
  }

  // ===========================================================================
  // 4. MARK NOTIFICATION AS READ (AJAX POST)
  // ===========================================================================
  function initMarkAsRead() {
    utils.delegate(document, '[data-mark-read]', 'click', function (e) {
      e.preventDefault();
      var el = this;
      var url = utils.getData(el, 'mark-read-url')
        || utils.getData(el, 'url')
        || el.getAttribute('href');

      if (!url) return;

      utils.ajax({
        url: url,
        method: 'POST',
        success: function () {
          var item = el.closest('.notification-item, .notification, li');
          if (item) {
            item.classList.remove('unread');
            item.classList.add('read');
          }
          el.remove();

          // Update badge
          var badge = utils.qs('.notification-badge, [data-notification-badge]');
          if (badge) {
            var current = parseInt(badge.textContent) || 1;
            var next = Math.max(0, current - 1);
            badge.textContent = next > 99 ? '99+' : (next || '');
            badge.style.display = next > 0 ? 'inline' : 'none';
          }
        }
      });
    });

    // Mark all as read
    var markAllBtn = utils.qs('[data-mark-all-read]');
    if (markAllBtn) {
      utils.on(markAllBtn, 'click', function (e) {
        e.preventDefault();
        var url = utils.getData(this, 'url') || '/notifications/api/mark-all-read/';

        utils.ajax({
          url: url,
          method: 'POST',
          success: function () {
            var items = utils.qsa('.notification-item.unread, .notification.unread');
            items.forEach(function (item) {
              item.classList.remove('unread');
              item.classList.add('read');
            });

            var badge = utils.qs('.notification-badge, [data-notification-badge]');
            if (badge) {
              badge.textContent = '';
              badge.style.display = 'none';
            }
          }
        });
      });
    }
  }

  // ===========================================================================
  // 5. CHART INITIALIZATION (Chart.js)
  // ===========================================================================
  function initCharts() {
    // Dashboard charts
    initChart('attendanceChart', 'doughnut', {
      labels: ['Present', 'Absent', 'Late'],
      data: [85, 10, 5],
      bg: ['#28a745', '#dc3545', '#ffc107']
    }, { cutout: '70%' });

    initChart('gradesChart', 'bar', {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
      data: [78, 82, 79, 91, 85, 88],
      bg: 'rgba(54, 162, 235, 0.6)',
      border: 'rgba(54, 162, 235, 1)'
    }, {
      scales: { y: { beginAtZero: true, max: 100 } }
    });

    // Analytics charts
    initChart('revenueChart', 'line', {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
      data: [12000, 15000, 13500, 17000, 19000, 22000, 18500, 21000, 24000, 26000, 28000, 31000],
      bg: 'rgba(40, 167, 69, 0.1)',
      border: '#28a745'
    }, {
      fill: true,
      tension: 0.4,
      scales: { y: { beginAtZero: true } }
    });

    initChart('enrollmentsChart', 'bar', {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
      data: [45, 52, 38, 61, 73, 68, 55, 59, 82, 91, 78, 95],
      bg: 'rgba(23, 162, 184, 0.6)',
      border: 'rgba(23, 162, 184, 1)'
    }, {
      scales: { y: { beginAtZero: true } }
    });

    // Student performance charts
    initChart('studentPerformanceChart', 'line', {
      labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6', 'Week 7', 'Week 8'],
      data: [65, 70, 68, 75, 72, 80, 85, 88],
      bg: 'rgba(111, 66, 193, 0.1)',
      border: '#6f42c1'
    }, {
      fill: true,
      tension: 0.3,
      scales: { y: { beginAtZero: true, max: 100 } }
    });

    // Course distribution
    initChart('courseDistChart', 'pie', {
      labels: ['AI Fundamentals', 'Machine Learning', 'Deep Learning', 'NLP', 'Computer Vision'],
      data: [30, 25, 20, 15, 10],
      bg: ['#007bff', '#28a745', '#ffc107', '#dc3545', '#6f42c1']
    });
  }

  function initChart(canvasId, type, data, opts) {
    var canvas = utils.qs('#' + canvasId);
    if (!canvas || typeof Chart === 'undefined') return;

    var config = {
      type: type,
      data: {
        labels: data.labels || [],
        datasets: [{
          label: data.label || '',
          data: data.data || [],
          backgroundColor: data.bg || (Array.isArray(data.data) ? 'rgba(0,123,255,0.2)' : []),
          borderColor: data.border || 'rgba(0,123,255,1)',
          borderWidth: data.borderWidth || 2
        }]
      },
      options: Object.assign({
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
          legend: { position: 'bottom' }
        }
      }, opts || {})
    };

    // If bg is array, use as-is for pie/doughnut colors
    if (type === 'pie' || type === 'doughnut') {
      config.data.datasets[0].backgroundColor = data.bg || [
        '#007bff', '#28a745', '#ffc107', '#dc3545', '#6f42c1',
        '#17a2b8', '#fd7e14', '#e83e8c', '#20c997', '#6610f2'
      ];
    }

    new Chart(canvas.getContext('2d'), config);
  }

  // ===========================================================================
  // 6. CALENDAR INTERACTION
  // ===========================================================================
  function initCalendar() {
    var calendar = utils.qs('[data-calendar], .dashboard-calendar');
    if (!calendar) return;

    var monthDisplay = utils.qs('.calendar-month', calendar);
    var yearDisplay = utils.qs('.calendar-year', calendar);
    var grid = utils.qs('.calendar-grid, .calendar-days', calendar);
    var prevBtn = utils.qs('.calendar-prev', calendar);
    var nextBtn = utils.qs('.calendar-next', calendar);
    var today = new Date();
    var currentMonth = today.getMonth();
    var currentYear = today.getFullYear();

    var months = [
      'January', 'February', 'March', 'April', 'May', 'June',
      'July', 'August', 'September', 'October', 'November', 'December'
    ];

    function renderCalendar(month, year) {
      if (!grid) return;

      var firstDay = new Date(year, month, 1).getDay();
      var daysInMonth = new Date(year, month + 1, 0).getDate();
      var todayDate = today.getDate();
      var todayMonth = today.getMonth();
      var todayYear = today.getFullYear();

      if (monthDisplay) monthDisplay.textContent = months[month];
      if (yearDisplay) yearDisplay.textContent = year;

      var html = '';
      // Day headers
      html += '<div class="calendar-header-row">';
      ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].forEach(function (d) {
        html += '<span class="calendar-day-header">' + d + '</span>';
      });
      html += '</div>';

      // Empty cells before first day
      html += '<div class="calendar-week">';
      for (var i = 0; i < firstDay; i++) {
        html += '<span class="calendar-day empty"></span>';
      }

      // Day cells
      for (var day = 1; day <= daysInMonth; day++) {
        var isToday = (day === todayDate && month === todayMonth && year === todayYear);
        var cls = 'calendar-day' + (isToday ? ' today' : '');
        html += '<span class="' + cls + '" data-date="' + year + '-' +
          String(month + 1).padStart(2, '0') + '-' + String(day).padStart(2, '0') + '">' +
          day + '</span>';

        if ((firstDay + day) % 7 === 0) {
          html += '</div><div class="calendar-week">';
        }
      }

      html += '</div>';
      grid.innerHTML = html;

      // Click handler for date
      grid.querySelectorAll('.calendar-day:not(.empty)').forEach(function (el) {
        utils.on(el, 'click', function () {
          var date = utils.getData(this, 'date');
          grid.querySelectorAll('.calendar-day').forEach(function (d) {
            d.classList.remove('selected');
          });
          this.classList.add('selected');

          // Trigger event
          var evt = new CustomEvent('calendarDateSelected', {
            detail: { date: date, element: this }
          });
          calendar.dispatchEvent(evt);
        });
      });
    }

    if (prevBtn) {
      utils.on(prevBtn, 'click', function () {
        currentMonth--;
        if (currentMonth < 0) { currentMonth = 11; currentYear--; }
        renderCalendar(currentMonth, currentYear);
      });
    }

    if (nextBtn) {
      utils.on(nextBtn, 'click', function () {
        currentMonth++;
        if (currentMonth > 11) { currentMonth = 0; currentYear++; }
        renderCalendar(currentMonth, currentYear);
      });
    }

    renderCalendar(currentMonth, currentYear);
  }

  // ===========================================================================
  // 7. DATATABLE-LIKE FUNCTIONALITY
  // ===========================================================================
  function initDataTable() {
    var tables = utils.qsa('[data-table], .data-table');
    tables.forEach(function (table) {
      var searchInput = utils.qs('[data-table-search="' + table.id + '"], .table-search[data-table="' + table.id + '"]');
      if (!searchInput) {
        // Auto-create search input
        searchInput = document.createElement('input');
        searchInput.type = 'text';
        searchInput.placeholder = 'Search table...';
        searchInput.className = 'form-control table-search mb-2';
        table.parentNode.insertBefore(searchInput, table);
      }

      // Search
      utils.on(searchInput, 'keyup', utils.debounce(function () {
        var query = searchInput.value.toLowerCase().trim();
        var rows = table.querySelectorAll('tbody tr');
        rows.forEach(function (row) {
          var text = row.textContent.toLowerCase();
          row.style.display = text.indexOf(query) !== -1 ? '' : 'none';
        });
      }, 250));

      // Sort on header click
      var headers = table.querySelectorAll('thead th');
      headers.forEach(function (th, colIndex) {
        if (utils.getData(th, 'sortable') === 'false') return;
        th.style.cursor = 'pointer';
        th.title = 'Click to sort';

        utils.on(th, 'click', function () {
          var ascending = utils.getData(th, 'sort-order') !== 'asc';
          var tbody = table.querySelector('tbody');
          var rows = Array.from(tbody.querySelectorAll('tr'));

          // Reset all headers
          headers.forEach(function (h) {
            h.classList.remove('sort-asc', 'sort-desc');
            utils.setData(h, 'sort-order', '');
          });

          rows.sort(function (a, b) {
            var aVal = (a.children[colIndex] || {}).textContent || '';
            var bVal = (b.children[colIndex] || {}).textContent || '';
            var aNum = parseFloat(aVal.replace(/[^0-9.-]/g, ''));
            var bNum = parseFloat(bVal.replace(/[^0-9.-]/g, ''));

            if (!isNaN(aNum) && !isNaN(bNum)) {
              return ascending ? aNum - bNum : bNum - aNum;
            }
            return ascending
              ? aVal.localeCompare(bVal)
              : bVal.localeCompare(aVal);
          });

          rows.forEach(function (row) { tbody.appendChild(row); });
          th.classList.add(ascending ? 'sort-asc' : 'sort-desc');
          utils.setData(th, 'sort-order', ascending ? 'asc' : 'desc');
        });
      });

      // Show/hide columns
      var toggleBtn = utils.qs('[data-column-toggle="' + table.id + '"]');
      if (toggleBtn) {
        utils.on(toggleBtn, 'click', function () {
          var panel = utils.qs('.column-toggle-panel[data-table="' + table.id + '"]');
          if (panel) panel.classList.toggle('visible');
        });
      }
    });
  }

  // ===========================================================================
  // 8. INLINE EDITING
  // ===========================================================================
  function initInlineEditing() {
    utils.delegate(document, '[data-inline-edit]', 'dblclick', function (e) {
      var el = this;
      if (el.querySelector('input, select, textarea')) return;

      var fieldType = utils.getData(el, 'inline-edit') || 'text';
      var currentValue = el.textContent.trim();
      var name = utils.getData(el, 'field') || utils.getData(el, 'name') || 'value';
      var input = null;

      if (fieldType === 'select') {
        var options = (utils.getData(el, 'options') || '').split(',');
        input = document.createElement('select');
        input.className = 'form-control form-control-sm inline-edit-input';
        input.name = name;
        options.forEach(function (opt) {
          var parts = opt.split(':');
          var option = document.createElement('option');
          option.value = parts[0] || parts[1] || opt;
          option.textContent = parts[1] || opt;
          if (option.value === currentValue) option.selected = true;
          input.appendChild(option);
        });
      } else if (fieldType === 'textarea') {
        input = document.createElement('textarea');
        input.className = 'form-control form-control-sm inline-edit-input';
        input.name = name;
        input.value = currentValue;
      } else {
        input = document.createElement('input');
        input.type = fieldType || 'text';
        input.className = 'form-control form-control-sm inline-edit-input';
        input.name = name;
        input.value = currentValue;
      }

      el.textContent = '';
      el.appendChild(input);
      input.focus();

      var save = function () {
        var newValue = input.value.trim();
        el.textContent = newValue || currentValue;
        el.classList.add('edited');

        // Trigger save event
        var evt = new CustomEvent('inlineSave', {
          detail: { name: name, value: newValue, oldValue: currentValue, element: el }
        });
        el.dispatchEvent(evt);
      };

      input.addEventListener('blur', save);
      input.addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter' && input.tagName !== 'TEXTAREA') { input.blur(); }
        if (ev.key === 'Escape') { el.textContent = currentValue; }
      });
    });
  }

  // ===========================================================================
  // 9. BULK ACTIONS
  // ===========================================================================
  function initBulkActions() {
    var tables = utils.qsa('[data-bulk-action]');
    tables.forEach(function (table) {
      var selectAll = utils.qs('[data-select-all]', table);
      var checkboxes = utils.qsa('[data-select-item]', table);
      var bulkBtn = utils.qs('[data-bulk-submit]', table);

      // Select all
      if (selectAll) {
        utils.on(selectAll, 'change', function () {
          checkboxes.forEach(function (cb) {
            cb.checked = selectAll.checked;
          });
          updateBulkState(table);
        });
      }

      // Individual checkboxes
      checkboxes.forEach(function (cb) {
        utils.on(cb, 'change', function () {
          var allChecked = Array.from(checkboxes).every(function (c) { return c.checked; });
          if (selectAll) selectAll.checked = allChecked;
          updateBulkState(table);
        });
      });

      // Bulk action button
      if (bulkBtn) {
        utils.on(bulkBtn, 'click', function (e) {
          e.preventDefault();
          var selected = Array.from(checkboxes)
            .filter(function (cb) { return cb.checked; })
            .map(function (cb) { return cb.value || cb.getAttribute('data-id'); });

          if (!selected.length) return;

          var action = utils.getData(bulkBtn, 'action') || '';
          var url = utils.getData(bulkBtn, 'url') || '';
          var confirmMsg = utils.getData(bulkBtn, 'confirm')
            || 'Are you sure you want to perform this action on ' + selected.length + ' item(s)?';

          if (!confirm(confirmMsg)) return;

          utils.ajax({
            url: url,
            method: 'POST',
            contentType: 'application/x-www-form-urlencoded',
            data: 'action=' + encodeURIComponent(action) +
              '&ids=' + encodeURIComponent(JSON.stringify(selected)),
            success: function () {
              checkboxes.forEach(function (cb) {
                if (cb.checked) {
                  var row = cb.closest('tr');
                  if (row) row.remove();
                }
              });
              if (selectAll) selectAll.checked = false;
              updateBulkState(table);
            }
          });
        });
      }
    });
  }

  function updateBulkState(table) {
    var selected = utils.qsa('[data-select-item]:checked', table);
    var countEl = utils.qs('[data-selected-count]', table);
    if (countEl) countEl.textContent = selected.length;
  }

  // ===========================================================================
  // 10. CONFIRM DIALOGS
  // ===========================================================================
  function initConfirmDialogs() {
    utils.delegate(document, '[data-confirm]', 'click', function (e) {
      var msg = utils.getData(this, 'confirm') || 'Are you sure?';
      if (!confirm(msg)) {
        e.preventDefault();
        return false;
      }
    });
  }

  // ===========================================================================
  // 11. FILE UPLOAD DRAG & DROP
  // ===========================================================================
  function initDragDropUpload() {
    var dropZones = utils.qsa('[data-drag-drop], .drop-zone');
    dropZones.forEach(function (zone) {
      var input = zone.querySelector('input[type="file"]');
      var preview = zone.querySelector('.drop-zone-preview, [data-preview]');

      ['dragenter', 'dragover'].forEach(function (evt) {
        utils.on(zone, evt, function (e) {
          e.preventDefault();
          e.stopPropagation();
          zone.classList.add('drag-over');
        });
      });

      ['dragleave', 'drop'].forEach(function (evt) {
        utils.on(zone, evt, function (e) {
          e.preventDefault();
          e.stopPropagation();
          zone.classList.remove('drag-over');
        });
      });

      utils.on(zone, 'drop', function (e) {
        var files = e.dataTransfer.files;
        if (input) {
          input.files = files;
          var changeEvt = new Event('change', { bubbles: true });
          input.dispatchEvent(changeEvt);
        }
        handleDroppedFiles(files, preview, zone);
      });

      if (input) {
        utils.on(input, 'change', function () {
          handleDroppedFiles(input.files, preview, zone);
        });
      }
    });
  }

  function handleDroppedFiles(files, preview, zone) {
    if (!files.length) return;
    if (!preview) {
      preview = zone.querySelector('.drop-zone-preview');
      if (!preview) {
        preview = document.createElement('div');
        preview.className = 'drop-zone-preview mt-2';
        zone.appendChild(preview);
      }
    }
    preview.innerHTML = '';
    Array.from(files).forEach(function (file) {
      var item = document.createElement('div');
      item.className = 'drop-zone-file badge badge-info mr-1 mb-1 p-2';
      item.textContent = file.name + ' (' + (file.size / 1024).toFixed(1) + ' KB)';
      preview.appendChild(item);
    });
  }

  // ===========================================================================
  // 12. ATTENDANCE MARKING
  // ===========================================================================
  function initAttendanceMarking() {
    var container = utils.qs('[data-attendance]');
    if (!container) return;

    var selectAll = utils.qs('[data-attendance-select-all]', container);
    var studentChecks = utils.qsa('[data-attendance-student]', container);
    var summaryEl = utils.qs('[data-attendance-summary]', container);

    // Select all
    if (selectAll) {
      utils.on(selectAll, 'change', function () {
        studentChecks.forEach(function (cb) {
          cb.checked = selectAll.checked;
        });
        updateAttendanceSummary();
      });
    }

    // Per student
    studentChecks.forEach(function (cb) {
      utils.on(cb, 'change', updateAttendanceSummary);
    });

    // Status buttons (present/absent/late)
    utils.delegate(container, '[data-attendance-status]', 'click', function () {
      var status = utils.getData(this, 'attendance-status');
      var studentId = utils.getData(this, 'student-id');
      if (studentId) {
        Array.from(studentChecks).forEach(function (cb) {
          if (utils.getData(cb, 'student-id') === studentId) {
            var statusInput = cb.closest('tr, .attendance-row')
              .querySelector('[data-attendance-status-input]');
            if (statusInput) statusInput.value = status;
          }
        });
      } else {
        // Apply to all visible
        studentChecks.forEach(function (cb) {
          var row = cb.closest('tr, .attendance-row');
          if (row && row.style.display !== 'none') {
            var statusInput = row.querySelector('[data-attendance-status-input]');
            if (statusInput) statusInput.value = status;
            row.className = row.className.replace(/status-(present|absent|late)/g, '');
            row.classList.add('status-' + status);
          }
        });
      }
    });

    function updateAttendanceSummary() {
      if (!summaryEl) return;
      var total = studentChecks.length;
      var checked = Array.from(studentChecks).filter(function (cb) { return cb.checked; }).length;
      summaryEl.textContent = checked + ' / ' + total + ' present';
    }

    updateAttendanceSummary();
  }

  // ===========================================================================
  // 13. QUIZ TIMER
  // ===========================================================================
  function initQuizTimer() {
    var timerEl = utils.qs('[data-quiz-timer], .quiz-timer');
    if (!timerEl) return;

    var totalSeconds = parseInt(utils.getData(timerEl, 'quiz-timer'))
      || parseInt(utils.getData(timerEl, 'time-limit'))
      || 0;
    if (totalSeconds <= 0) return;

    var display = timerEl.querySelector('.timer-display') || timerEl;
    var form = timerEl.closest('form') || utils.qs('[data-quiz-form]');

    function formatTime(sec) {
      var h = Math.floor(sec / 3600);
      var m = Math.floor((sec % 3600) / 60);
      var s = sec % 60;
      return String(h).padStart(2, '0') + ':' +
             String(m).padStart(2, '0') + ':' +
             String(s).padStart(2, '0');
    }

    function tick() {
      if (totalSeconds <= 0) {
        display.textContent = '00:00:00';
        timerEl.classList.add('time-up');

        if (form) {
          // Auto-submit
          var submitBtn = form.querySelector('[type="submit"]');
          if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.value = 'Time Up';
          }
          form.submit();
        }
        return;
      }

      display.textContent = formatTime(totalSeconds);
      totalSeconds--;

      // Warning classes
      if (totalSeconds < 60) {
        timerEl.classList.add('timer-critical');
        timerEl.classList.remove('timer-warning');
      } else if (totalSeconds < 300) {
        timerEl.classList.add('timer-warning');
        timerEl.classList.remove('timer-critical');
      }
    }

    tick();
    window.quizTimerInterval = setInterval(tick, 1000);
  }

  // ===========================================================================
  // 14. DYNAMIC FORM ADDITIONS
  // ===========================================================================
  function initDynamicForms() {
    utils.delegate(document, '[data-add-field], .add-field-btn', 'click', function (e) {
      e.preventDefault();
      var container = utils.qs(utils.getData(this, 'add-field') || utils.getData(this, 'target'));
      if (!container) container = this.parentElement.querySelector('.dynamic-fields');
      if (!container) return;

      var template = utils.qs('[data-template]', container);
      if (!template) return;

      var clone = template.cloneNode(true);
      clone.removeAttribute('data-template');
      clone.style.display = '';
      clone.removeAttribute('hidden');

      // Clear input values
      clone.querySelectorAll('input, textarea, select').forEach(function (input) {
        input.value = '';
        input.name = input.name.replace(/__prefix__/g, container.children.length - 1);
      });

      container.insertBefore(clone, template);
    });

    utils.delegate(document, '[data-remove-field], .remove-field-btn', 'click', function (e) {
      e.preventDefault();
      var field = this.closest('[data-field], .dynamic-field');
      if (field && field.parentElement.children.length > 2) {
        field.remove();
      }
    });
  }

  // ===========================================================================
  // 15. AJAX FORM SUBMISSIONS
  // ===========================================================================
  function initAjaxForms() {
    var forms = utils.qsa('[data-ajax-form]');
    forms.forEach(function (form) {
      utils.on(form, 'submit', function (e) {
        e.preventDefault();

        var submitBtn = form.querySelector('[type="submit"]');
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = submitBtn.getAttribute('data-loading') || 'Saving...';
        }

        var formData = new FormData(form);
        var url = form.getAttribute('action') || window.location.href;
        var method = form.getAttribute('method') || 'POST';
        var feedback = form.querySelector('.form-feedback, [data-form-feedback]') ||
          (function () {
            var el = document.createElement('div');
            el.className = 'form-feedback mt-2';
            form.appendChild(el);
            return el;
          })();

        var isMultipart = form.getAttribute('enctype') === 'multipart/form-data';

        utils.ajax({
          url: url,
          method: method,
          data: isMultipart ? formData : new URLSearchParams(formData).toString(),
          contentType: isMultipart ? false : 'application/x-www-form-urlencoded',
          csrf: true,
          success: function (resp) {
            feedback.className = 'form-feedback alert alert-success mt-2';
            feedback.innerHTML = 'Saved successfully.';

            if (submitBtn) {
              submitBtn.disabled = false;
              submitBtn.textContent = submitBtn.getAttribute('data-original-text') || 'Save';
            }

            // Trigger custom event
            var evt = new CustomEvent('ajaxFormSuccess', {
              detail: { form: form, response: resp }
            });
            form.dispatchEvent(evt);

            // If redirect URL
            var redirect = form.getAttribute('data-redirect');
            if (redirect) { window.location.href = redirect; }
          },
          error: function (status, statusText) {
            feedback.className = 'form-feedback alert alert-danger mt-2';
            feedback.innerHTML = 'Error: ' + statusText + ' (Status ' + status + ')';

            if (submitBtn) {
              submitBtn.disabled = false;
              submitBtn.textContent = submitBtn.getAttribute('data-original-text') || 'Save';
            }
          }
        });
      });
    });
  }

  // ===========================================================================
  // 16. LIVE SEARCH WITH DEBOUNCE
  // ===========================================================================
  function initLiveSearch() {
    var inputs = utils.qsa('[data-live-search]');
    inputs.forEach(function (input) {
      var targetSelector = utils.getData(input, 'live-search');
      var target = targetSelector ? utils.qs(targetSelector) : input.closest('.search-container');
      if (!target) {
        target = input.parentElement;
      }

      var items = target.querySelectorAll('li, tr, .search-item, [data-searchable]');

      var performSearch = utils.debounce(function () {
        var query = input.value.toLowerCase().trim();
        items.forEach(function (item) {
          var text = item.textContent.toLowerCase();
          item.style.display = text.indexOf(query) !== -1 ? '' : 'none';
        });

        // Show/hide no results
        var visible = Array.from(items).filter(function (i) { return i.style.display !== 'none'; }).length;
        var noResults = target.querySelector('.no-results-message');
        if (visible === 0) {
          if (!noResults) {
            noResults = document.createElement('div');
            noResults.className = 'no-results-message text-muted text-center py-2';
            noResults.textContent = 'No results found.';
            target.appendChild(noResults);
          }
          noResults.style.display = '';
        } else {
          if (noResults) noResults.style.display = 'none';
        }
      }, 300);

      utils.on(input, 'input', performSearch);
      utils.on(input, 'keyup', function (e) {
        if (e.key === 'Escape') {
          input.value = '';
          performSearch();
        }
      });
    });
  }

  // ===========================================================================
  // INIT — DOMContentLoaded
  // ===========================================================================
  document.addEventListener('DOMContentLoaded', function () {
    initSidebar();
    initNavHighlight();
    initNotificationPolling();
    initMarkAsRead();
    initCharts();
    initCalendar();
    initDataTable();
    initInlineEditing();
    initBulkActions();
    initConfirmDialogs();
    initDragDropUpload();
    initAttendanceMarking();
    initQuizTimer();
    initDynamicForms();
    initAjaxForms();
    initLiveSearch();
  });

})();
