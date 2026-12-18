FAIL: The diff shows no widgets-specific sidebar handling or create behavior; widgets use generic content CRUD.

- Widgets list permission passes if the sidebar or any sidebar is show_in_rest, or permissions_check passes.: not met — the shown widgets routes use the generic editor/administrator role dependency; there is no sidebar visibility or permissions_check logic.
- Widgets get_items returns empty for HEAD, filters sidebar strictly and skips widgets whose preparation errors.: not met — the shown generic listing does not handle HEAD, filter by sidebar, or skip preparation errors.
- Widgets get_item and delete_item return 404 rest_widget_not_found when the widget is in no sidebar.: not met — generic retrieval and deletion only return a generic “Not found” for missing content and do not check sidebar membership.
- Widgets create_item responds 201 with context=edit after saving into the requested sidebar, returning the save error on failure.: not met — generic creation returns content without sidebar assignment or context handling, and does not show save-error handling.

FAIL: Most legacy behaviors are not implemented or evidenced in the delivered files.
- Widgets update_item runs the batch workaround, returns the save error on failure and reassigns the sidebar only when the param is present and different.: not met — The widgets route is generic CRUD; no batch workaround, save-error handling, or conditional sidebar reassignment is shown.
- Widgets forced delete builds the response first, fires delete_widget and calls the widget update callback.: not met — The delete route performs generic database deletion; none of the required widget behavior is shown.
- ImageModel destroy, save and shouldBeCropped follow the dossier rules.: not met — No ImageModel destroy implementation is shown; the Python helpers do not demonstrate destroy behavior.
- ChoiceList initialize applies the type and data defaults, protocol stripping, random-current handling, defaultName by index, filename choice and url-match selection.: not met — `initialize_choices` shows protocol stripping, random-current handling, defaults, filename choice, and URL-match selection, but does not apply the supplied `type` to choices or otherwise establish the required type and data defaults.
- ChoiceList orders newest first, handles the random choice and removes older duplicate crops.: not met — Choices are sorted and duplicate attachment IDs are removed, but the random choice is appended and no handling of duplicate crops is shown.
- Model metadata lookup prefers explicit metadata, raises on unknown ids, queries only unchecked explicit ids and caches the provider list for 86400 s under the versioned key.: not met — No model metadata lookup or provider-list cache implementation is shown.
- A provider counts as configured only if listing model metadata succeeds, and any exception yields false.: not met — No provider configuration check based on listing model metadata is shown.
- Abilities list and categories pagination computes max_pages by ceiling, sends string headers and clamps the prev link.: not met — No abilities or categories pagination implementation is shown.

FAIL: The shown diff contains no category slug/read-capability implementation or abilities endpoints/schema/method enforcement.
- Category slugs match the lowercase hyphenated pattern and category reads require the read capability.: not met — the shown category routes are generic entity routes with no slug validation or read-capability check.
- Abilities list always forces meta.show_in_rest and returns 404 rest_ability_not_found for hidden abilities.: not met — no abilities list or hidden-ability handling is shown.
- Abilities list schema is readonly, with description, required_capabilities, input_schema, output_schema and meta limited to view and edit contexts.: not met — no abilities schema is shown.
- Ability run enforces the HTTP method by annotation, returning 405 rest_ability_invalid_method otherwise.: not met — no ability run route or method enforcement is shown.

FAIL: The diff does not implement the required ability, application-password, or attachment-sideload functionality.

- Ability run rejects input in the wrong location with 400 rest_ability_invalid_input_location.: not met — No ability-run endpoint or validation for input location is shown.
- Ability run permission failures return rest_ability_cannot_execute with 401 when logged out and 403 when logged in.: not met — The shown endpoints use generic bearer authentication and role errors, with no ability-run error code.
- Ability run results keep empty objects as objects after output-schema preparation.: not met — No ability-run output-schema preparation is shown.
- Application password routes accept user_id as digits or me and check per-action capabilities (including the uuid for read and edit) with the documented error codes.: not met — No application-password routes, user_id handling, capability checks, UUID handling, or documented error codes are shown.
- Creating an application password returns 201 with a Location header and exposes new_password only in that response.: not met — No application-password creation route or response containing Location/new_password is shown.
- Deleting all application passwords returns deleted true and the count.: not met — No application-password deletion route or deletion-count response is shown.
- Attachment sideload validates image_size against sizes registered at request time and records files in _wp_sideloaded_file.: not met — No attachment sideload implementation, request-time image-size validation, or _wp_sideloaded_file recording is shown.

FAIL: The diff does not implement attachment finalize, attachment URL validation, or autosave behavior.

- Attachment finalize accepts at most 100 sub_sizes with the documented entry fields.: not met — No attachment finalize endpoint, `sub_sizes` validation, or limit of 100 is shown.
- Attachment create with an invalid or private url returns 400 rest_invalid_url.: not met — No attachment-specific create handler or URL validation returning `rest_invalid_url` is shown.
- Autosave create updates the parent directly only for an author's unlocked draft, otherwise it creates a per-user autosave revision.: not met — No autosave endpoint or logic for author, lock, draft, or revision handling is shown.
- Autosave revisions are created only when content or revisioned meta differs, and one autosave per author is overwritten.: not met — No autosave revision model, comparison logic, or per-author overwrite behavior is shown.

FAIL: Autosave behavior, block-directory capability checks, 81 route-handler coverage, and unchanged public API signatures are not demonstrated.

- Autosave reads return 404 rest_post_invalid_id or rest_post_no_autosave as documented.: not met — No autosave routes or documented error responses are shown.
- Block directory search requires both install_plugins and activate_plugins.: not met — No evidence of block directory search or either capability check is shown.
- The Tech Stack item PHP (1945), JavaScript (464) is replaced by Python 3.11 + FastAPI + PostgreSQL.: not met — FastAPI and PostgreSQL configuration are shown, but no Tech Stack item replacement or Python 3.11 evidence is shown.
- The 81 file-routed PHP route handlers are ported to FastAPI routing.: not met — The evidence shows generic routes for eight entity kinds, not 81 ported PHP handlers.
- All database access uses parameterised queries and public API signatures stay unchanged.: not met — SQLAlchemy queries appear parameterised, but unchanged public API signatures are not demonstrated.