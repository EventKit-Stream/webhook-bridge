# Ko-fi Bridge

Ko-fi Bridge is a hosted, multi-user service that forwards Ko-fi webhook events to live WebSocket clients. Each user gets an isolated stream by using a private token in their webhook and WebSocket URLs. No shared server secret or account setup is required.

## Use the hosted service

Visit **[kofi-bridge.eventkit.stream](https://kofi-bridge.eventkit.stream)** to create a private webhook/WebSocket URL pair and try the interactive demo. The page can generate a random 256-bit token, or you can choose your own URL-safe token. A generated token is more secure because it is harder to guess; if you choose your own, keep it private and avoid predictable values.

Your Ko-fi webhook URL has this shape:

```text
https://kofi-bridge.eventkit.stream/webhook/YOUR_PRIVATE_TOKEN
```

Connect your overlay or application to the matching WebSocket URL:

```text
wss://kofi-bridge.eventkit.stream/ws/YOUR_PRIVATE_TOKEN
```

Treat both URLs as secrets: anyone who knows the token can send events to or listen to that stream. Use HTTPS/WSS and do not post the URLs publicly. The bridge disables access logging for tokenized routes; if you put another proxy in front, configure it not to log request paths. The URL token identifies your stream; Ko-fi's `verification_token` payload field is forwarded unchanged but is not used for routing.

The bridge forwards events only to currently connected clients. It does not save, replay, or expose a directory of users or tokens. Multiple WebSocket clients can listen to the same URL, while different tokens receive isolated events.

## Run your own instance

Python 3.13+ and [uv](https://docs.astral.sh/uv/) are required for local development.

```sh
uv sync --all-groups
uv run webhook-bridge
```

The API listens on `http://127.0.0.1:8000`. The URL token is supplied per request; there is no global Ko-fi secret to configure.

### Docker Compose

```sh
docker compose -f docker/compose.yaml up --build
```

The bridge is available on port 8000 by default. Set `PORT` and `LOG_LEVEL` in the environment to change its port and logging verbosity. Docker-related files, including the Compose example and both image definitions, are kept in [docker/](docker/).

Published images:

- `ghcr.io/eventkit-stream/webhook-bridge:latest` (bridge)
- `ghcr.io/eventkit-stream/webhook-bridge:latest-docs` (documentation site)

Release-tagged documentation images use the matching `-docs` suffix (for example, `:v1.2.3-docs`).

## API

### `POST /webhook/{token}`

Accepts Ko-fi's `application/x-www-form-urlencoded` request with a `data` field containing the JSON event. The token in the URL selects the destination stream. Valid JSON objects are acknowledged even when no WebSocket clients are connected.

### `GET /ws/{token}`

Upgrades to a WebSocket subscribed to the stream selected by the URL token. Each webhook is delivered as one JSON message. Send `ping` to receive `pong`.

### `GET /health` and `GET /version`

Return service health and the running application version.

## Development

```sh
uv run pytest
uv run pytest --cov=webhook_bridge --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run pre-commit run --all-files
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the local development workflow and [CHANGELOG.md](CHANGELOG.md) for release notes.

## License

MIT. See [LICENSE](LICENSE).
