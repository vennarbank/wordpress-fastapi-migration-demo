<!-- factory:release-notes:job-2ef84761 -->
## [Unreleased] — Add WordPress-compatible REST API foundations

### Added
- Added legacy-style REST endpoints for entities, autosaves, block types, block rendering, abilities, application passwords, attachments, and related WordPress resources.
- Added bearer-token authentication, capability checks, database-backed entity storage, pagination headers, and `HEAD` handling.
- Added validation for category slugs, ability names, block names, image sizes, attachment metadata, and request payloads.
- Added CI checks for Python compilation and tests.

### Changed
- Added configurable database and JWT signing-key integration with standardized authentication and authorization errors.
- Added WordPress-style response fields, status codes, links, filtering, and resource-not-found behavior across supported routes.

### Fixed
- Enforced ownership and access restrictions for autosaves and protected resource operations.

