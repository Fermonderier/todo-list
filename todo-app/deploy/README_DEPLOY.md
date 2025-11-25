## Развёртывание на VPS (Ubuntu 22.04) без домена и SSL

Ниже два варианта: A) через Docker Compose (проще), B) нативно (systemd + Nginx).

### 0) Доступ на сервер
```bash
ssh root@<IP_сервера>
apt update && apt upgrade -y
```

### 1) Создать пользователя
```bash
adduser webadmin
usermod -aG sudo webadmin
```

### Вариант A — Docker Compose

1. Установить Docker и compose-plugin:
```bash
apt install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo $VERSION_CODENAME) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
usermod -aG docker webadmin
```
Перелогиньтесь под `webadmin` или `newgrp docker`.

2. Скопировать проект на сервер:
```bash
scp -r . webadmin@<IP_сервера>:/home/webadmin/todo-app
```

3. Запуск:
```bash
ssh webadmin@<IP_сервера>
cd ~/todo-app
docker compose up -d --build
```
Откройте:
- Frontend: `http://<IP_сервера>:8080`
- API: `http://<IP_сервера>:8000`

Логи:
```bash
docker compose logs -f
```
Остановить:
```bash
docker compose down
```

### Вариант B — Нативно (systemd + Nginx)

1. Установить зависимости:
```bash
sudo apt install -y python3-venv nginx
```

2. Подготовить директории:
```bash
sudo mkdir -p /opt/todo
sudo mkdir -p /var/www/timur_todo_list
sudo chown -R webadmin:webadmin /opt/todo /var/www/timur_todo_list
```

3. Залить файлы:
```bash
# фронтенд-статик
scp -r frontend/* webadmin@<IP_сервера>:/var/www/timur_todo_list/
# бэкенд-код
scp -r app requirements.txt webadmin@<IP_сервера>:/opt/todo/
```

4. Установить виртуальное окружение и зависимости:
```bash
ssh webadmin@<IP_сервера>
cd /opt/todo
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
deactivate
```

5. systemd unit:
```bash
sudo cp ~/todo-app/deploy/systemd/todo-api.service /etc/systemd/system/todo-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now todo-api
sudo systemctl status todo-api --no-pager
```

6. Nginx сайт:
```bash
sudo cp ~/todo-app/deploy/nginx/mywebsite.conf /etc/nginx/sites-available/timur_todo_list
sudo ln -sf /etc/nginx/sites-available/timur_todo_list /etc/nginx/sites-enabled/timur_todo_list
sudo nginx -t
sudo systemctl restart nginx
```

Проверка: `http://<IP_сервера>` (сайт timur_todo_list) — фронтенд, и он обращается к `/api` (проксируется на `127.0.0.1:8000`).

Логи:
```bash
sudo journalctl -u todo-api -f
sudo tail -f /var/log/nginx/timur_todo_list.access.log /var/log/nginx/timur_todo_list.error.log
```

### Примечания
- По умолчанию фронтенд использует `window.API_BASE="/api"` (файл `frontend/config.js`), так что с reverse proxy будет работать без CORS.
- SSL и домен не настраиваются по заданию; позже можно добавить `certbot` и `server_name`.
- Для обновления нативного деплоя: перезалить `app/`, `pip install -r requirements.txt` при изменении зависимостей, затем `sudo systemctl restart todo-api`.


