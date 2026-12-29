# FastAPI and Python naming conventions

Use this reference when naming or reviewing directories, modules, routers,
dependencies, Pydantic schemas, ORM models, exceptions, functions, and test
files in FastAPI / Python projects.

## Hard rules vs. team conventions

- **Language / runtime requirements:** Python package and module names must be
  valid Python identifiers if imported directly (`[a-z_][a-z0-9_]*`); hyphens
  (`user-routes.py`) cannot be imported with standard `import` statements.
- **PEP 8 & Ruff (`pep8-naming` / `N` rules):** Widely enforced in FastAPI
  repositories via Ruff or Flake8 (`N801`–`N818`, `N999`). Check `pyproject.toml` for
  configured rules (`[tool.ruff.lint]`) before proposing changes.
- **Project structure:** FastAPI does not mandate one directory tree. Match the
  existing layout (`app/` layered vs. `src/<feature>/` domain-modular) before
  creating new directories.

## Directories and modules

| Artifact | Rule / convention | Pattern | Examples | Avoid |
| --- | --- | --- | --- | --- |
| Distribution / repo root | Packaging convention | `kebab-case` or `snake_case` | `billing-api/`, `my_service/` | Spaces, uppercase |
| Importable Python package | PEP 8 (short, lowercase, avoid hyphens; avoid underscores when practical) | `lowercase` or `snake_case` | `app/`, `routers/`, `schemas/`, `core/` | `my-routers/`, `UserModule/` |
| Python module (`.py`) | PEP 8 | `snake_case.py` | `user_service.py`, `auth_dependencies.py` | `UserService.py`, `user-service.py` |
| Package initializer | Python requirement | `__init__.py` | `app/routers/__init__.py` | Custom names |
| Entrypoint module | FastAPI convention | `main.py` | `app/main.py` | `ApplicationEntry.py` |
| Test files | Pytest discovery rule | `test_*.py` or `*_test.py` (both discovered; follow the repo) | `tests/test_users.py`, `tests/api/test_auth.py` | `users.spec.py` |

- **Module filenames (`N999`, `A005`):** no stdlib name at an import root (repo
  root, `src/`, or the directory of the script being run). A top-level
  `logging.py`, `types.py`, or `email.py` shadows the stdlib and breaks unrelated
  imports; use `log_config.py`. Inside a package (`app/logging.py`) it is safe at
  runtime and flagged only with Ruff's `strict-checking`.
- **Duplicate test basenames:** `tests/api/test_auth.py` plus
  `tests/services/test_auth.py` fails collection unless each directory has
  `__init__.py` or `--import-mode=importlib` is set. Check this before reusing a
  test filename.

### Layered vs. feature-modular layouts

- **Layered (FastAPI official "Bigger Applications" style):** Best for small to
  medium services: `app/main.py`, `app/dependencies.py`, `app/routers/`,
  `app/schemas/`, `app/models/`, `app/services/`, `app/core/`.
- **Feature / domain-modular:** Preferred as services grow large:
  `app/users/router.py`, `app/users/schemas.py`, `app/users/service.py`,
  `app/users/models.py`, `app/users/dependencies.py`. Avoid mixing both styles
  in the same `app/` tree without a clear boundary.

## Code identifiers (PEP 8 & Ruff `pep8-naming`)

| Identifier | Rule | Pattern | Examples |
| --- | --- | --- | --- |
| Class | PEP 8 / `N801` | `CapWords` (`PascalCase`); keep standard acronyms uppercase | `UserService`, `HTTPClient`, `OAuthProvider` |
| Custom exception | PEP 8 / `N818` | `CapWords` ending in `Error` | `InsufficientBalanceError`, `TokenExpiredError` |
| TypeVar / ParamSpec | PEP 8 | Short `CapWords` with `T` or descriptive suffix | `T`, `ModelT`, `ResponseT` |
| Function / method | PEP 8 / `N802` | `snake_case` starting with a verb | `create_user`, `verify_access_token` |
| Path operation function | PEP 8 / OpenAPI `operationId` | `<verb>_<resource>` in `snake_case` | `list_orders`, `get_order_by_id`, `cancel_order` |
| Function argument | PEP 8 / `N803` | `snake_case` | `user_id`, `include_archived` |
| Local / class variable | PEP 8 / `N806`, `N815` | `snake_case` | `active_items`, `retry_count` |
| Module constant | PEP 8 | `UPPER_SNAKE_CASE` | `DEFAULT_PAGE_SIZE`, `ACCESS_TOKEN_EXPIRE_MINUTES` |
| Private / internal member | PEP 8 | Leading single underscore `_name` | `_build_cache_key`, `_parse_header` |
| Avoid built-in shadowing | `A001`–`A003` | Append trailing `_` if needed, or rename (never `_` on a Django model field: system check error) | `type_` / `user_type`, `id_` / `item_id` |

## FastAPI-specific objects

### Routers (`APIRouter`)

- Name the module after the plural resource or capability (`users.py`,
  `invoices.py`, `health.py`), and keep the router object inside named `router`
  so callers can import modules cleanly without name collisions:

  ```python
  from .routers import items, users

  app.include_router(users.router)
  app.include_router(items.router)
  ```

- Keep URL path segments `kebab-case` and plural (`/user-profiles/{user_id}`),
  while Python path parameters remain `snake_case` (`user_id: UUID`).
- **Renaming a handler can break generated clients.** The default `operationId` is
  function name + path + method (`list_users_users__get`). It is already unique,
  so duplicate function names in different routers do not collide, but renaming
  the function **or** the path changes it and renames client methods.
- Check for a custom `generate_unique_id_function` before naming or renaming a
  handler. If it returns only `route.name`, function names must be unique across
  all routers; the docs' `{tag}-{name}` form needs uniqueness only per tag.
- Prefer descriptive handler names (`list_users`, `list_items`) over `get_all` or
  `index`; they surface in docs and generated clients.

### Dependencies and `Annotated` type aliases

- Name dependency functions as `<verb>_<noun>` (`get_db_session`,
  `get_current_user`, `require_admin_role`).
- When creating reusable `Annotated[..., Depends(...)]` type aliases (recommended
  by FastAPI for readability), use `PascalCase` with a clear `Dep` suffix:
  - `SessionDep = Annotated[AsyncSession, Depends(get_db_session)]`
  - `CurrentUserDep = Annotated[User, Depends(get_current_user)]`

### Pydantic schemas vs. ORM models

Keep HTTP contract models (Pydantic `BaseModel`) distinct from persistence
models (SQLAlchemy / SQLModel) in both module location and class naming so the
two do not collide on import:

| Purpose | Recommended naming | Example |
| --- | --- | --- |
| Request payload (create) | `<Resource>Create` or `<Resource>CreateRequest` | `UserCreate` |
| Request payload (partial update) | `<Resource>Update` or `<Resource>PatchRequest` | `UserUpdate` |
| Response payload | `<Resource>Read`, `<Resource>Response`, or `<Resource>Out` | `UserResponse` |
| Shared base schema | `<Resource>Base` | `UserBase` |
| Internal / DB-backed schema | `<Resource>InDB` | `UserInDB` |
| ORM table model (if suffix needed) | `<Resource>` (in `models/`) or `<Resource>Model` | `User` / `UserModel` |
| Settings (`pydantic-settings`) | `<Scope>Settings` | `AppSettings`, `DatabaseSettings` |

Choose one suffix family (`*Create` / `*Update` / `*Response` or
`*Request` / `*Response`) per project and apply it consistently.

### Pydantic field names and JSON camelCase aliases

- Keep Python attribute names on Pydantic models in `snake_case` (`created_at`,
  `first_name`) to comply with PEP 8 and Ruff `N815`.
- When a React/Next.js frontend expects `camelCase` JSON keys, use Pydantic v2
  `alias_generator=to_camel` (with `validate_by_name=True, validate_by_alias=True`
  in Pydantic v2.11+, or `populate_by_name=True` in v2.0–2.10) on a shared base
  schema instead of writing `camelCase` Python attributes directly. See
  [cross-stack-and-sources.md](cross-stack-and-sources.md) for the full
  alignment pattern.
