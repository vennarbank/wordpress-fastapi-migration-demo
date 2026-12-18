FAIL: The evidence does not demonstrate all required legacy handlers or the documented widget and ability behavior.

- The target service exposes the eight legacy handlers with verified paths, methods, and dynamic-route behavior.: not met — The excerpt shows only partial route registration and is truncated before the complete handler definitions; eight handlers are not verified.
- Unsupported base-controller operations return invalid-method with HTTP 405.: met — `unsupported_controller_operation` is tested for HTTP 405 with detail code `invalid-method`, and the wildcard route methods are asserted.
- Widget reads, mutations, sidebar assignment, edit context, and deletion force behavior match the documented rules.: not met — The evidence only shows generic entity routes; it does not demonstrate sidebar access, widget save/update/delete behavior, edit context, or `force` handling.
- Ability categories and listings enforce the documented names, read capability, filters, pagination, HEAD behavior, and 404 behavior.: not met — Only standalone validators and generic entity pagination/read capability are shown; category and ability-specific routes, filters, `show_in_rest`, pagination links, HEAD behavior, and 404 rules are not demonstrated.

FAIL: The provided excerpts are truncated and do not demonstrate the required end-to-end behavior for any criterion.
- Ability execution enforces method selection, input locations, preparation ordering, authorization errors, and output preparation.: not met — The excerpt does not show the ability execution implementation or its required validations and preparation flow.
- Application-password operations enforce capability checks, user resolution, creation response headers, update actions, and deletion counts.: not met — The excerpt only shows generic entity routes and does not demonstrate application-password-specific operations, headers, actions, or deletion counts.
- Attachment routes and payloads enforce the documented enablement, action, image-size, metadata, MIME, count, and public-URL rules.: not met — Although image-size and finalization helper functions are shown, the attachment routes, enablement, actions, metadata, count, and public-URL enforcement are not demonstrated.
- Autosave routes preserve parent resolution, permissions, draft-lock decisions, storage, comparison, ownership, schemas, and documented errors.: not met — The autosave route declaration is truncated before its implementation, so the required behavior cannot be verified.

FAIL: The evidence does not demonstrate preservation of the required endpoint behaviors, and comment-route handling is absent.

- Block-directory, block-pattern category, and block-pattern endpoints preserve authorization, transformation, filtering, migration, serialization, and link behavior.: not met — The evidence only shows generic entity routes and a block-name validator; it does not demonstrate the specified block-directory or block-pattern behaviors.

- Block rendering, block types, and synced patterns preserve validation, permissions, 404 behavior, response fields, links, and metadata promotion.: not met — The evidence shows only a registered block-types route assertion and generic validation helpers; rendering, synced patterns, permissions, 404 behavior, links, and metadata promotion are not demonstrated.

- Comment routes preserve reaction validation, capability restrictions, query preparation, pagination, HEAD behavior, and aggregated reaction handling.: not met — No comment-specific reaction validation, capability logic, query preparation, pagination, HEAD handling, or aggregation is shown.