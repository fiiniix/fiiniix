Ubuntu VPS Deployment Guide — WebSocket & Voice Chat (nginx + Daphne + Redis)

Date: 2026-06-05

Overview
- Purpose: production-ready steps to run this Django + Channels app on an Ubuntu VPS behind nginx, using Daphne + Redis for ASGI and channel layers, with HTTPS via Certbot.
- Assumptions: you control an Ubuntu server (root or sudo), have a domain name pointing to the VPS, and will run Daphne as a systemd service. Static/media served by nginx. Optional Docker Compose instructions included at the end.

1) Prepare server and system packages

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv nginx git redis-server build-essential libpq-dev
sudo systemctl enable --now redis-server
```

2) Create project user and Python venv

```bash
sudo adduser --disabled-password --gecos "" fiiniix
sudo mkdir -p /var/www/fiiniix
sudo chown fiiniix:fiiniix /var/www/fiiniix
# as fiiniix user
python3 -m venv /var/www/fiiniix/venv
source /var/www/fiiniix/venv/bin/activate
pip install --upgrade pip
pip install -r /path/to/requirements.txt  # ensure daphne, channels, channels_redis, websockets present
```

3) Repository and environment variables

- Clone your repo into `/var/www/fiiniix/app` (or deploy your code there).
- Create an `.env` or set system environment variables for:
  - `DJANGO_SECRET_KEY`
  - `DATABASE_URL` (if using Postgres)
  - `REDIS_URL` (e.g. `redis://127.0.0.1:6379/0`)

4) Django settings for production (recommended edits in `fiiniixtech/settings.py`)

- Security and hosts:
```python
DEBUG = False
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')
ALLOWED_HOSTS = ['yourdomain.com']
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
```

- Channel layer (Redis):
```python
REDIS_URL = os.getenv('REDIS_URL', 'redis://127.0.0.1:6379')
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [REDIS_URL],
        },
    },
}
```

- Keep `ASGI_APPLICATION = 'fiiniixtech.asgi.application'`.

5) Collect static, migrate, file permissions

```bash
source /var/www/fiiniix/venv/bin/activate
cd /var/www/fiiniix/app
python manage.py migrate --noinput
python manage.py collectstatic --noinput
# ensure media dir exists and owned by web user
mkdir -p /var/www/fiiniix/media
chown -R fiiniix:www-data /var/www/fiiniix/media
chown -R fiiniix:www-data /var/www/fiiniix/app
```

6) systemd service for Daphne

Create `/etc/systemd/system/fiiniix-daphne.service` (edit paths):

```ini
[Unit]
Description=fiiniix Daphne ASGI server
After=network.target

[Service]
User=fiiniix
Group=www-data
WorkingDirectory=/var/www/fiiniix/app
Environment=DJANGO_SETTINGS_MODULE=fiiniixtech.settings
Environment=REDIS_URL=redis://127.0.0.1:6379/0
ExecStart=/var/www/fiiniix/venv/bin/daphne -b 127.0.0.1 -p 8001 fiiniixtech.asgi:application
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now fiiniix-daphne
sudo journalctl -u fiiniix-daphne -f
```

7) nginx configuration (example `/etc/nginx/sites-available/fiiniix`)

```nginx
upstream fiiniix_upstream {
    server 127.0.0.1:8001;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location /static/ {
        alias /var/www/fiiniix/app/static/;
    }

    location /media/ {
        alias /var/www/fiiniix/media/;
    }

    location /ws/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable and test nginx:

```bash
sudo ln -s /etc/nginx/sites-available/fiiniix /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

8) Obtain TLS with Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
# confirm certificates and auto-renew
sudo systemctl status certbot.timer
```

9) Cookie domain and reverse proxy notes
- Ensure you access the site by `yourdomain.com` (not by IP) so cookies set by Django are sent for WS upgrades.
- After TLS, your nginx will proxy WebSocket upgrades; Daphne bound to `127.0.0.1:8001` will see authenticated connections if the browser is logged in.

10) Redis persistence and tuning
- Redis default is fine for simple channel layer. For production, configure persistence and protected access.
- Example `/etc/redis/redis.conf` improvements: set `supervised systemd`, tune `maxmemory` and eviction policy if required.

11) Optional: Running multiple Daphne workers & load balancing
- Start additional Daphne instances (ports 8001, 8002) and make nginx upstream point to both; `channels_redis` ensures group messages reach all processes.

12) Optional Docker Compose (quick)
- If you prefer containers, I can add a `docker-compose.yml` with services: `web` (Daphne), `nginx`, `redis`, and `db` (Postgres). Tell me if you want this.

13) Testing authenticated WebSocket (on server or locally)
- Use the provided `tmp_ws_auth_test.py` (in repo) to POST-login and open a WebSocket using the `sessionid` cookie.
- Or, from the browser: log in, open devtools Console and run:

```js
var s = new WebSocket((location.protocol==='https:'?'wss':'ws') + '://' + location.host + '/ws/chat/<conversation_id>/');
s.onopen = ()=>console.log('open');
s.onmessage = e=>console.log('msg', e.data);
s.onclose = ()=>console.log('closed');
```

14) Media storage recommendation
- For scale, store uploaded voice files in S3 or another object store, not on VPS disk. Configure `django-storages` and update `MEDIA_URL`.

15) Troubleshooting checklist
- If WS returns 403: browser is not sending session cookie (check domain, secure flag, and that user is logged in over the same host/domain and protocol).
- If realtime messages not delivered across processes: ensure `CHANNEL_LAYERS` uses Redis and all Daphne instances use same Redis.
- If audio doesn't play: confirm `audio` upload is saved and `audio_file.url` is reachable via nginx `/media/` path.

Next steps I can do for you
- Write and place `fiiniix-daphne.service` and nginx config file in the repo for you to copy to the server.
- Create a `docker-compose.yml` for container deployment.
- Run an authenticated websocket test (you provide test credentials or `sessionid`).

---

Files in the repo that help testing and deployment:
- `WEBSOCKET_SETUP_EXPORT.md` — development/debug notes.
- `ubuntu_vps_export.md` — this file (production-focused).
- `start_daphne.sh`, `start_daphne_windows.bat` — examples to start Daphne locally.
- `tmp_ws_auth_test.py` — authenticated websocket test template.

If you want, I will now add the `fiiniix-daphne.service` and the nginx site config files into the repo so you can copy them directly to the server. Would you like that? If yes, should I add them under a new `deploy/` directory? 
