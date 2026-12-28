FROM cgr.dev/chainguard/nginx:latest
USER nginx
COPY docs/index.html docs/styles.css docs/app.js /usr/share/nginx/html/
COPY docs/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
