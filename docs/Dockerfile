FROM nginxinc/nginx-unprivileged:alpine
COPY docs/index.html docs/styles.css docs/app.js /usr/share/nginx/html/
COPY docs/nginx.conf /etc/nginx/conf.d/default.conf
USER nginx
EXPOSE 8080
