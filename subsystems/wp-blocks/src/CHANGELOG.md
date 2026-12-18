<!-- factory:release-notes:job-a506fcb2 -->
## [Unreleased] — Add WordPress-compatible API and block rendering foundation

### Added
- Added authenticated CRUD endpoints for WordPress-style posts, pages, users, comments, taxonomies, media, widgets, and options.
- Added JWT bearer authentication, role and capability checks, password hashing, resource validation, and conflict handling.
- Added block rendering support for widgets, previews, queries, pagination, result counts, featured-image caching, login forms, and responsive layout classes.
- Added CI checks for Python compilation and tests.

### Changed
- Added PostgreSQL-backed persistence for WordPress resources and users.

### Fixed
- Ensured invalid, missing, unauthorized, or empty rendering inputs return safe empty output where applicable.

