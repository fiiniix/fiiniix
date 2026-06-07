WebSocket & Voice Chat - Debug Export

Date: 2026-06-05

Summary
- Resolved WebSocket 404 by running the project under an ASGI server (Daphne) instead of Django's `runserver`.
- Verified Channels/ASGI routing is correct; `fiiniixtech.asgi` and `fiiniixtech.routing` expose `/ws/notifications/` and `/ws/chat/<id>/`.
- Current local test: Daphne is running and rejects unauthenticated WebSocket connections with HTTP 403, indicating AuthMiddlewareStack is active.
- Chat message POST endpoint accepts audio uploads and the server sends group messages via `channel_layer.group_send`.

How to reproduce locally (development)

1) Activate your venv and start Daphne (example for Windows PowerShell):

```powershell
C:\GBEMILEKE\PROJECT\PYTHON\DJANGO\env_dj4\Scripts\python.exe -m daphne fiiniixtech.asgi:application --bind 0.0.0.0 --port 8000
```

Linux/macOS (bash):

```bash
/path/to/venv/bin/python -m daphne fiiniixtech.asgi:application --bind 0.0.0.0 --port 8000
```

2) Open your site in the browser using the same host in the address bar that Daphne is bound to (e.g. `http://127.0.0.1:8000/` or `http://192.168.1.185:8000/`).
3) Log in with a user account so the browser has a valid Django `sessionid` cookie.
4) Open the chat page; the page's JavaScript will open a WebSocket to `/ws/chat/<conversation_id>/` and should connect (check browser console for `open`).

Quick unauthenticated test (server must be running):
- A basic test script `tmp_ws_test.py` was used (present in repo during debug). It will get HTTP 403 if unauthenticated.

Authenticated WebSocket test template
- See `tmp_ws_auth_test.py` in the repo. It logs into Django (POST to login), extracts the `sessionid` cookie, and uses it for a websocket connection. Provide credentials or copy session cookie to run it.

Files added
- WEBSOCKET_SETUP_EXPORT.md (this file)
- start_daphne.sh — simple launcher for *nix
- start_daphne_windows.bat — simple launcher for Windows
- tmp_ws_auth_test.py — template to perform an authenticated websocket handshake test

Production recommendations (short)
- Do NOT use `InMemoryChannelLayer` in production. Use `channels_redis.core.RedisChannelLayer` with a dedicated Redis instance.
- Use an ASGI server (Daphne or Uvicorn) behind a reverse proxy (nginx) configured to proxy WebSocket upgrades.
- Use a process manager (systemd, supervisor) to run Daphne/Uvicorn workers.
- Set `DEBUG = False`, move `SECRET_KEY` to an environment variable, and configure `ALLOWED_HOSTS`.
- Serve static files and media via nginx or cloud storage (S3) rather than Django.
- Ensure secure cookies: set `SESSION_COOKIE_SECURE = True`, `CSRF_COOKIE_SECURE = True`, and enable HTTPS.
- For file uploads (voice messages), prefer durable, scalable storage (S3) in production and set appropriate access policies.

settings.py snippets

- Channel layers (production):

```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [os.getenv('REDIS_URL', 'redis://127.0.0.1:6379')],
        },
    },
}
```

- Security flags (set in your production environment):

```python
DEBUG = False
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')
ALLOWED_HOSTS = ['yourdomain.com']
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
```

Example nginx websocket proxy snippet

```nginx
location /ws/ {
    proxy_pass http://127.0.0.1:8000/ws/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```

systemd unit (example)

```ini
[Unit]
Description=Daphne for fiiniix
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/fiiniix
ExecStart=/path/to/venv/bin/python -m daphne fiiniixtech.asgi:application --bind 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Next steps you can take
- If you want, I can run an authenticated WS test now (I need a test account credentials or a `sessionid` cookie value).
- If you plan to deploy to production, tell me whether you have Redis and nginx available and I will provide a step-by-step deployment snippet and a `systemd` service I can write for you.


