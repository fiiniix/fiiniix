document.addEventListener('DOMContentLoaded', function () {
  var chatRoot = document.getElementById('fiiniix-chat-root');
  if (!chatRoot) {
    return;
  }

  var conversationId = chatRoot.getAttribute('data-conversation-id');
  var currentUserId = parseInt(chatRoot.getAttribute('data-user-id'), 10);
  var sendUrl = chatRoot.getAttribute('data-send-url');
  var messages = document.getElementById('fiiniix-chat-messages');
  var form = document.getElementById('fiiniix-chat-form');

  if (!sendUrl && conversationId) {
    sendUrl = '/chat/conversation/' + conversationId + '/send/';
  }

  var input = document.getElementById('fiiniix-chat-input');
  var sendButton = document.getElementById('fiiniix-chat-send');
  var recordButton = document.getElementById('fiiniix-chat-record');
  var status = document.getElementById('fiiniix-chat-status');

  // Messages container and input are essential. form and sendButton are used for submission.
  if (!input || !messages) {
    console.error('Chat input or messages container not found in DOM.', { input: !!input, messages: !!messages });
    return;
  }

  console.log('Chat room JS initialized for conversation:', conversationId);

  var protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
  var socket = null;
  var mediaRecorder = null;
  var recordedChunks = [];
  var renderedMessages = {};

  if (recordButton && (!navigator.mediaDevices || !window.MediaRecorder)) {
    recordButton.style.display = 'none';
  }

  function getCookie(name) {
    var value = '; ' + document.cookie;
    var parts = value.split('; ' + name + '=');
    if (parts.length === 2) {
      return parts.pop().split(';').shift();
    }
    return '';
  }

  function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
  }

  function appendMessage(message) {
    if (message.id && renderedMessages[message.id]) {
      return;
    }

    if (message.id) {
      renderedMessages[message.id] = true;
    }

    var mine = String(message.sender_id) === String(currentUserId);
    var item = document.createElement('div');
    item.className = mine ? 'fiiniix-chat-message mine' : 'fiiniix-chat-message';
    item.innerHTML = '<div class="fiiniix-chat-bubble"><div class="fiiniix-chat-bubble-content"><p></p><audio controls class="fiiniix-chat-audio"></audio></div><small></small></div>';

    var bodyText = message.body || message.message || '';
    var textElement = item.querySelector('p');
    var audioElement = item.querySelector('audio');

    if (bodyText) {
      textElement.textContent = bodyText;
    } else {
      textElement.textContent = 'Voice message';
    }

    if (message.audio_url) {
      audioElement.src = message.audio_url;
      audioElement.style.display = 'block';
    } else {
      audioElement.style.display = 'none';
    }

    item.querySelector('small').textContent = message.created_at || 'Just now';
    messages.appendChild(item);
    scrollToBottom();
  }

  function setStatus(text) {
    if (status) {
      status.textContent = text || '';
    }
  }

  function connectSocket() {
    try {
      if (!conversationId) {
        console.error('WebSocket error: Missing data-conversation-id attribute');
        return;
      }
      socket = new WebSocket(protocol + '://' + window.location.host + '/ws/chat/' + conversationId + '/');
    } catch (error) {
      setStatus('Live connection unavailable. Messages will still send.');
      return;
    }

    socket.onopen = function () {
      setStatus('');
    };

    socket.onmessage = function (event) {
      var data = {};
      try {
        data = JSON.parse(event.data);
      } catch (error) {
        return;
      }

      if (data.type === 'chat_message') {
        appendMessage(data.message);
      }
    };

    socket.onclose = function () {
      setStatus('Live connection paused. Messages will still send.');
    };
  }

  function handleSendMessage(event) {
    if (event) {
      event.preventDefault();
    }

    var body = input.value.trim();
    if (!body && !recordedChunks.length) return;

    if (!sendUrl) {
      console.error('Chat root is missing data-send-url attribute.');
      setStatus('Configuration error. Please contact support.');
      return;
    }

    if (sendButton) {
      sendButton.disabled = true;
    }
    if (recordButton) {
      recordButton.disabled = true;
    }
    setStatus('Sending...');

    console.log('Posting message to:', sendUrl);

    var formData = new FormData();
    formData.append('message', body);

    if (recordedChunks.length) {
      var blob = new Blob(recordedChunks, { type: 'audio/webm' });
      formData.append('audio', blob, 'voice_message.webm');
    }

    fetch(sendUrl, {
      method: 'POST',
      headers: {
        'X-CSRFToken': getCookie('csrftoken')
      },
      body: formData
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error('Message could not be sent');
        }
        return response.json();
      })
      .then(function (data) {
        console.log('Message sent successfully');
        appendMessage(data.message);
        setStatus('');
        input.value = '';
        recordedChunks = [];
        if (recordButton) {
          recordButton.textContent = '🎙 Record';
        }
        input.focus();
      })
      .catch(function (error) {
        console.error('Fetch error:', error);
        setStatus('Message could not be sent. Please try again.');
      })
      .finally(function () {
        if (sendButton) {
          sendButton.disabled = false;
        }
        if (recordButton) {
          recordButton.disabled = false;
        }
      });
  }

  function toggleRecording() {
    if (!navigator.mediaDevices || !window.MediaRecorder) {
      setStatus('Voice recording is not supported by your browser.');
      return;
    }

    if (mediaRecorder && mediaRecorder.state === 'recording') {
      mediaRecorder.stop();
      return;
    }

    navigator.mediaDevices.getUserMedia({ audio: true })
      .then(function (stream) {
        mediaRecorder = new MediaRecorder(stream);
        recordedChunks = [];

        mediaRecorder.ondataavailable = function (event) {
          if (event.data && event.data.size > 0) {
            recordedChunks.push(event.data);
          }
        };

        mediaRecorder.onstop = function () {
          if (stream.getTracks) {
            stream.getTracks().forEach(function (track) { track.stop(); });
          }
          setStatus('Audio recorded. Submit to send.');
          if (recordButton) {
            recordButton.textContent = '🎙 Record';
          }
        };

        mediaRecorder.start();
        setStatus('Recording...');
        if (recordButton) {
          recordButton.textContent = '🛑 Stop';
        }
      })
      .catch(function (error) {
        console.error('Microphone access denied or unavailable:', error);
        setStatus('Unable to access microphone.');
      });
  }

  if (form) {
    form.addEventListener('submit', handleSendMessage);
  }

  // Attach click listener to button regardless of type to ensure it captures events
  if (sendButton) {
    sendButton.addEventListener('click', handleSendMessage);
  }

  if (recordButton) {
    recordButton.addEventListener('click', function (event) {
      event.preventDefault();
      toggleRecording();
    });
  }

  connectSocket();
  scrollToBottom();
});
