FROM nginx:1.27-alpine

WORKDIR /usr/share/nginx/html
COPY frontend/index.html /usr/share/nginx/html/index.html
COPY frontend/config.js /usr/share/nginx/html/config.js
COPY frontend/main.js /usr/share/nginx/html/main.js
COPY frontend/styles.css /usr/share/nginx/html/styles.css
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
