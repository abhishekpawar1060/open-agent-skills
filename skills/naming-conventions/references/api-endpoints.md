# API endpoints, parameters, fields

Follow an existing API style when one is published.

## Paths

- Use lowercase, hyphenated nouns rather than verbs.
- Prefer plural collection names: `/customers`.
- Nest at most two levels: `/customers/{id}/orders`.
- Avoid trailing slashes and file extensions.
- Version explicitly: `/v1/customers`.

## Methods

| Action | Method | Path |
| --- | --- | --- |
| List | GET | `/customers` |
| Read | GET | `/customers/{id}` |
| Create | POST | `/customers` |
| Replace | PUT | `/customers/{id}` |
| Update | PATCH | `/customers/{id}` |
| Delete | DELETE | `/customers/{id}` |

For non-CRUD actions, use a sub-resource verb:
`POST /orders/{id}/cancel`.

## Query parameters

- Use the same case style as JSON fields.
- Common names include `page`, `page_size`, `sort`, `filter`, and `fields`.
- Use `sort=-created_at` for descending order.

## JSON fields

- Choose `snake_case` or `camelCase`; never mix styles.
- Prefix booleans with `is_` or `has_`.
- Use ISO 8601 UTC timestamps with `_at` suffixes.
- Use strings for IDs that may exceed JavaScript integer range.

## Errors

Use standard HTTP status codes and a consistent error body, such as RFC 9457
problem details.
