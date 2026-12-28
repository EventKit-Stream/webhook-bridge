FROM busybox:latest AS bundle
COPY docs/index.html /tmp/index.html
COPY docs/app.js /tmp/app.js
RUN awk '\
  index($0, "<!-- app-js-bundle -->") {\
  if (++bundled != 1) exit 1;\
  print "  <script>";\
  while ((getline line < "/tmp/app.js") > 0) print line;\
  close("/tmp/app.js");\
  print "  </script>";\
  next;\
  }\
  { print }\
  END { if (bundled != 1) exit 1 }\
  ' /tmp/index.html > /tmp/index.bundled.html

FROM registry.access.redhat.com/hi/nginx:latest-fips
USER nginx
COPY --from=bundle --chown=nginx /tmp/index.bundled.html /usr/share/nginx/html/index.html
COPY docs/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["nginx", "-t"]
