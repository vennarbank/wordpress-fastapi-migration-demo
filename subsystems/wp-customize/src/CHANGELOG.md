<!-- factory:release-notes:job-24de92e7 -->
## [Unreleased] — Add a FastAPI service for legacy WordPress operations

### Added
- Expose health and WordPress-compatible resource endpoints, with JWT Bearer authentication and `edit_theme_options` authorization for protected operations.
- Add PostgreSQL engine configuration and helpers for legacy Customizer, menu, and widget behavior.

### Changed
- Add menu request validation, nonce checks, and normalized search inputs.
- Add CI checks for Python compilation and tests.

### Fixed
- None.

