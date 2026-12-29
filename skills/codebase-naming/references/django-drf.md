# Django and Django REST Framework naming conventions

Use this reference when naming or reviewing Django apps, modules, models,
views, serializers, ViewSets, URL routes, management commands, and tests.

## Hard rules vs. team conventions

- **Python / Django requirements:** App names must be valid Python package
  identifiers (no hyphens or spaces). Django automatically maps `<app>_<model>`
  for default table names (and `app_label:url-name` namespaces).
- **Model and field names (system checks):** fields must not end in `_` (E001),
  contain `__` (E002), or be named `pk` (E003); model names must not start or end
  with `_` (E023) or contain `__` (E024). `check`, `migrate`, and `runserver`
  fail otherwise. Do not use the PEP 8 trailing-underscore trick on model fields:
  name it `kind` or `order_type`, not `type_`.
- **App label:** the last path component is the app label and must be unique
  project-wide (`shop.orders` and `legacy.orders` clash); otherwise set
  `AppConfig.label`. Do not rename an app folder or label once migrations exist
  as part of a naming cleanup. To move the folder only, keep the old `label`.
  Treat a label change as a data migration.
- **PEP 8 & Ruff:** Modules, functions, and model fields use `snake_case`;
  classes use `PascalCase`. Name the first view parameter `request` (after
  `self` in CBV methods); this is Django style, not enforced.
- **Out of scope:** Explicit `db_table` overrides, PostgreSQL constraints, and
  index naming are database-object conventions.

## Apps and modules

| Artifact | Rule / convention | Pattern | Examples | Avoid |
| --- | --- | --- | --- | --- |
| Django app folder | Python package rule | Short lowercase `snake_case` (avoid hyphens) | `accounts/`, `billing/`, `order_history/` | `user-accounts/`, `AccountsApp/` |
| Standard app modules | Django convention | Exact lowercase filenames | `models.py`, `views.py`, `urls.py`, `serializers.py`, `admin.py`, `signals.py`, `apps.py` | `Models.py`, `userViews.py` |
| Split module packages (large apps) | Python package pattern | `models/`, `views/`, `serializers/` with `__init__.py` | `models/order.py`, `views/checkout.py` | Mixing `views.py` and `views/` in the same app |
| Management command | Django discovery rule | `management/commands/<command_name>.py` (`snake_case`) | `management/commands/sync_invoices.py` | `syncInvoices.py` |
| Template / static namespace | Django template loader rule | `templates/<app_name>/<model>_<action>.html` | `templates/orders/order_detail.html` | Flat un-namespaced `templates/detail.html` |
| Test files | Django / pytest discovery | `test_<area>.py` or `tests/test_<area>.py` | `tests/test_serializers.py` | `serializers.spec.py` |

## Code identifiers (Django & DRF)

| Artifact | Pattern | Examples | Notes |
| --- | --- | --- | --- |
| Django Model class | Singular `PascalCase` noun | `UserProfile`, `OrderItem` | Django models represent one record; avoid `UserProfiles` or `UserModel`. |
| Model field | `snake_case` | `first_name`, `created_at`, `is_verified` | Never use `camelCase` or a trailing `_` on Django model fields. |
| AppConfig class (`apps.py`) | `<AppPascalCase>Config` | `OrdersConfig`, `UserAccountsConfig` | Match `AppConfig.name` to the dotted Python path. |
| Form class (`forms.py`) | `<Subject><Purpose>Form` | `UserRegistrationForm`, `OrderFilterForm` | Use `ModelForm` suffix only if disambiguating. |
| Function-Based View (FBV) | `snake_case` verb phrase | `order_detail`, `create_checkout_session` | Name the first argument `request` (convention). |
| Class-Based View (CBV) | `<Resource><Action>View` | `OrderListView`, `OrderDetailView` | Match Django generic view suffixes (`ListView`, `DetailView`, `UpdateView`). |
| DRF APIView / GenericView | `<Resource><Action>APIView` | `UserListCreateAPIView`, `InvoiceRetrieveAPIView` | Keep consistent with standard `View` vs `APIView` across the project. |
| DRF Serializer | `<Model><Variant>Serializer` | `OrderSerializer`, `OrderCreateSerializer`, `OrderSummarySerializer` | Always end with `Serializer`. |
| DRF ViewSet | `<Resource>ViewSet` | `OrderViewSet`, `UserProfileViewSet` | Register on router with plural `kebab-case` prefix and singular `basename`. |
| DRF `@action` method | `snake_case` method (`url_path` `kebab-case` if multi-word) | `def reset_password(...)` with `url_path="reset-password"` | DRF preserves underscores in default `url_path` (`reset_password/`), while `url_name` auto-converts underscores to hyphens (`user-reset-password`). Pass `url_path` explicitly for `kebab-case` URLs. |
| DRF Permission / Filter / Pagination | `<Purpose>Permission`, `<Model>Filter`, `<Style>Pagination` | `IsWorkspaceOwner`, `OrderFilter`, `StandardCursorPagination` | Permissions often start with `Is*` or `Has*`. |

## URL paths and URL names (`urls.py`)

- **URL path segments:** Plural lowercase `kebab-case` (`path("user-profiles/", ...)`).
- **URL `name=` and `app_name`:** Define `app_name = "<app>"` in `<app>/urls.py`,
  and name routes consistently as `<resource>-list`, `<resource>-detail`, or
  `<resource>-<action>` (e.g., `orders:order-list`, `orders:order-detail`).
- **DRF routers:** `router.register("user-profiles", UserProfileViewSet, basename="userprofile")`
  generates `userprofile-list` and `userprofile-detail` automatically.
