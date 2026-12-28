# Changelog

Notable changes to this project are documented here. This project follows
[Semantic Versioning](https://semver.org/).

## [0.1.1] - 2026-12-28

### Changed

- Require Python 3.15 for development, CI, and the bridge container.

## [0.1.0] - 2026-12-27

### Added

- Initial Python and uv project with a Ko-fi webhook-to-WebSocket bridge.
- URL-token webhook and WebSocket endpoints, health checks, and version endpoint.
- Per-user URL-token routing for isolated simultaneous streams without a shared secret.
- Unit, integration, and live-server end-to-end tests.
- Ruff, ty, pytest, pytest-cov, and pre-commit configuration.
- Docker Compose, separate bridge and documentation images, and GHCR publishing.
- GitHub Actions quality, test, release-gate, and Trivy security workflows.
- Hosted-service guide with a live demo, contribution guide, and deployment documentation.
