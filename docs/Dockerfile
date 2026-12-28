FROM registry.access.redhat.com/hi/nginx:latest-fips
USER nginx
COPY docs/index.html docs/styles.css docs/app.js /usr/share/nginx/html/
COPY docs/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["nginx", "-t"]
