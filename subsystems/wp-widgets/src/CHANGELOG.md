<!-- factory:release-notes:job-cf738c6a -->
## [Unreleased] — Add WordPress-compatible API and widget behavior

### Added
- Add FastAPI routes for WordPress-style entity endpoints and legacy widget file paths.
- Add compatibility handling for text-widget classification, rendering, visual mode, gallery attributes, and registration hooks.

### Changed
- Rendered widget media elements receive a `max-width:100%` style unless one is already set.
- Widget rendering restores the prior post context and gallery guard after processing.

