(function () {
  if (!window.FIINIIX_NOTIFICATIONS_ENABLED) {
    return;
  }

  var locationOrigin = window.location.origin || window.location.protocol + '//' + window.location.host;
  var socketUrl = locationOrigin.replace(/^http/, 'ws') + '/ws/notifications/';
  var socket = null;
  var reconnectTimer = null;
  var reconnectDelay = 2000;

  // ─── Voice Alert System (Web Speech API) ─────────────────────────────────────
  var voiceEnabled = true;

  function speak(text) {
    if (!voiceEnabled) { return; }
    if (!window.speechSynthesis) { return; }
    try {
      // Cancel any pending utterance
      window.speechSynthesis.cancel();
      var utterance = new SpeechSynthesisUtterance(text);
      utterance.volume = 1;
      utterance.rate = 0.95;
      utterance.pitch = 1;
      utterance.lang = 'en-GB';
      // Prefer a slightly warmer voice if available
      var voices = window.speechSynthesis.getVoices();
      if (voices.length) {
        var preferred = voices.find(function (v) {
          return v.lang === 'en-GB' || v.lang === 'en-US';
        });
        if (preferred) { utterance.voice = preferred; }
      }
      window.speechSynthesis.speak(utterance);
    } catch (e) {
      // silent fail — not all browsers support TTS
    }
  }

  // Load voices asynchronously (Chrome requires this)
  if (window.speechSynthesis && window.speechSynthesis.onvoiceschanged !== undefined) {
    window.speechSynthesis.onvoiceschanged = function () {};
  }

  // Inject a floating voice toggle button so staff can mute/unmute
  function injectVoiceToggle() {
    if (document.getElementById('fiiniix-voice-btn')) { return; }
    var btn = document.createElement('button');
    btn.id = 'fiiniix-voice-btn';
    btn.title = 'Toggle voice alerts';
    btn.innerHTML = '🔊';
    btn.style.cssText = [
      'position:fixed',
      'bottom:80px',
      'right:20px',
      'z-index:9998',
      'width:44px',
      'height:44px',
      'border:none',
      'border-radius:50%',
      'background:linear-gradient(135deg,#0d9488,#0f766e)',
      'color:#fff',
      'font-size:18px',
      'cursor:pointer',
      'box-shadow:0 4px 14px rgba(0,0,0,0.2)',
      'transition:opacity 0.2s',
    ].join(';');
    btn.addEventListener('click', function () {
      voiceEnabled = !voiceEnabled;
      btn.innerHTML = voiceEnabled ? '🔊' : '🔇';
      btn.style.opacity = voiceEnabled ? '1' : '0.55';
    });
    document.body.appendChild(btn);
  }

  // Only render the toggle for staff pages (presence of staff notification list element)
  document.addEventListener('DOMContentLoaded', function () {
    if (document.getElementById('staff-notification-list')) {
      injectVoiceToggle();
    }
  });
  // ─────────────────────────────────────────────────────────────────────────────

  function ensureToastContainer() {
    var container = document.getElementById('fiiniix-notification-toasts');
    if (container) {
      return container;
    }

    container = document.createElement('div');
    container.id = 'fiiniix-notification-toasts';
    container.style.position = 'fixed';
    container.style.right = '16px';
    container.style.top = '80px';
    container.style.zIndex = '9999';
    container.style.width = 'min(360px, calc(100vw - 32px))';
    document.body.appendChild(container);
    return container;
  }

  function addStaffNotification(data) {
    var list = document.getElementById('staff-notification-list');
    var badge = document.getElementById('staff-notification-count');
    var empty = document.getElementById('staff-notification-empty');

    if (badge) {
      badge.textContent = String((parseInt(badge.textContent || '0', 10) || 0) + 1);
      badge.style.display = 'inline-block';
    }

    if (!list) {
      return;
    }

    if (empty) {
      empty.remove();
    }

    var item = document.createElement('li');
    item.className = 'notification-message';
    item.innerHTML =
      '<a href="' + (data.url || '#') + '">' +
      '<div class="media d-flex">' +
      '<div class="media-body flex-grow-1">' +
      '<p class="noti-details"><span class="noti-title"></span> <span class="noti-message"></span></p>' +
      '<p class="noti-time"><span class="notification-time">Just now</span></p>' +
      '</div></div></a>';

    item.querySelector('.noti-title').textContent = data.title || 'Notification';
    item.querySelector('.noti-message').textContent = data.message || '';
    list.insertBefore(item, list.firstChild);

    // ── Voice alert for staff ──────────────────────────────────────────────────
    speak(data.title + '. ' + data.message);
  }

  function addCustomerNotification(data) {
    var list = document.getElementById('customer-notification-list');
    var badge = document.getElementById('customer-notification-count');
    var empty = document.getElementById('customer-notification-empty');

    if (badge) {
      badge.textContent = String((parseInt(badge.textContent || '0', 10) || 0) + 1);
      badge.style.display = 'inline-block';
    }

    if (!list) {
      return;
    }

    if (empty) {
      empty.remove();
    }

    var item = document.createElement('li');
    var link = document.createElement('a');
    link.className = 'dropdown-item';
    link.href = data.url || '#';
    link.innerHTML = '<strong></strong><br><small></small>';
    link.querySelector('strong').textContent = data.title || 'Notification';
    link.querySelector('small').textContent = data.message || '';
    item.appendChild(link);
    list.insertBefore(item, list.firstChild);
  }

  function showToast(data) {
    var container = ensureToastContainer();
    var toast = document.createElement('div');
    var borderColor = data.level === 'success' ? '#198754' : data.level === 'warning' ? '#ffc107' : '#0dcaf0';

    toast.style.background = '#fff';
    toast.style.borderLeft = '4px solid ' + borderColor;
    toast.style.boxShadow = '0 8px 24px rgba(0, 0, 0, 0.16)';
    toast.style.marginBottom = '12px';
    toast.style.padding = '12px 14px';
    toast.style.borderRadius = '6px';
    toast.style.fontSize = '14px';
    toast.style.position = 'relative';
    toast.style.animation = 'fiiniix-slide-in 0.3s ease';
    toast.innerHTML = '<strong></strong><div style="margin-top:4px;color:#475569;"></div>';
    toast.querySelector('strong').textContent = data.title || 'Notification';
    toast.querySelector('div').textContent = data.message || '';

    if (data.url) {
      toast.style.cursor = 'pointer';
      toast.addEventListener('click', function () {
        window.location.href = data.url;
      });
    }

    container.appendChild(toast);
    setTimeout(function () {
      toast.style.opacity = '0';
      toast.style.transition = 'opacity 0.4s';
      setTimeout(function () { toast.remove(); }, 400);
    }, 7000);
  }

  // Inject slide-in keyframe CSS once
  (function injectAnimationCSS() {
    if (document.getElementById('fiiniix-toast-style')) { return; }
    var style = document.createElement('style');
    style.id = 'fiiniix-toast-style';
    style.textContent = '@keyframes fiiniix-slide-in{from{opacity:0;transform:translateX(40px)}to{opacity:1;transform:translateX(0)}}';
    document.head.appendChild(style);
  })();

  function handleNotification(data) {
    addStaffNotification(data);
    addCustomerNotification(data);
    showToast(data);
  }

  function connect() {
    console.log('[Fiiniix Notifications] Attempting connection to:', socketUrl);
    socket = new WebSocket(socketUrl);

    socket.onopen = function () {
      console.log('[Fiiniix Notifications] WebSocket connection established successfully.');
      reconnectDelay = 2000;
    };

    socket.onmessage = function (event) {
      console.log('[Fiiniix Notifications] Received message event:', event.data);
      var data = {};
      try {
        data = JSON.parse(event.data);
      } catch (error) {
        console.error('[Fiiniix Notifications] Failed to parse message JSON:', error);
        return;
      }

      if (data.type === 'notification') {
        console.log('[Fiiniix Notifications] Routing notification:', data);
        handleNotification(data);
      }
    };

    socket.onclose = function (event) {
      console.warn('[Fiiniix Notifications] WebSocket connection closed. Code:', event.code, 'Reason:', event.reason);
      clearTimeout(reconnectTimer);
      reconnectTimer = setTimeout(connect, reconnectDelay);
      reconnectDelay = Math.min(reconnectDelay * 2, 30000);
      console.log('[Fiiniix Notifications] Reconnecting in ' + reconnectDelay + 'ms...');
    };

    socket.onerror = function (error) {
      console.error('[Fiiniix Notifications] WebSocket error occurred:', error);
    };
  }

  connect();
})();
