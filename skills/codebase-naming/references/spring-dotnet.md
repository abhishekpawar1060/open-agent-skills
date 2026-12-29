# Java (Spring Boot) and C# (.NET) naming conventions

Use this reference when naming or reviewing packages/namespaces, classes,
interfaces, records, methods, fields, and Spring Boot or ASP.NET Core endpoints
and services.

## Hard rules vs. team conventions

- **Compiler requirement (Java):** a `public` top-level
  class/interface/record/enum **must** live in a `.java` file with the exact same
  name (`UserService.java`).
- **Conventions, not compiler-checked:**
  - Java package = directory path. `javac` accepts a mismatch, but source-path
    lookup and IDEs expect a match.
  - C# `PascalCase`, `I` prefix, and one type per file. Only analyzers or
    `.editorconfig` enforce them, so check those before calling something a
    violation, and report it as style, not breakage.
- **Runtime behaviour from names:** Spring bean names and `*Impl` classes, and
  ASP.NET Core action names (see the traps under each stack).
- **Team conventions:** Spring Boot layered vs feature-first packages, `*Impl`
  suffix usage, and C# private field prefix (`_camelCase` vs `camelCase`).

## Java & Spring Boot

| Artifact | Convention | Examples | Avoid |
| --- | --- | --- | --- |
| Package | All-lowercase reverse domain (`com.<org>.<app>.<feature>`); no hyphens or underscores | `com.acme.billing.order`, `com.acme.billing.auth` | `com.acme.BillingApp`, `com.acme.user_service` |
| Source file & primary type | Exact `PascalCase` match | `OrderController.java`, `OrderService.java` | `order_controller.java` |
| Spring Boot main class | `<App>Application` in root package | `BillingApplication.java` | Placing `Application` inside a subpackage |
| Controller | `<Resource>Controller` | `OrderController`, `AuthController` | `OrdersCtrl` |
| Service | `<Resource>Service` (`<Resource>ServiceImpl` only if an interface + single impl coexist) | `OrderService`, `StripePaymentService` | Using `*ServiceImpl` when there is no interface or alternative impl |
| Repository | `<Entity>Repository` (extends `JpaRepository` / `CrudRepository`) | `OrderRepository`, `UserRepository` | `OrderDaoImpl` alongside `*Repository` |
| Entity vs. DTO / Record | `<Entity>` (or `<Entity>Entity`) vs `<Action><Entity>Request` / `<Entity>Response` | `Order`, `CreateOrderRequest`, `OrderResponse` | Exposing JPA `@Entity` classes directly in controllers |
| Configuration class | `<Topic>Config` or `<Topic>Properties` | `SecurityConfig`, `JwtProperties` | `Configs` |
| Exception class | `<Reason>Exception` (Java standard) | `OrderNotFoundException`, `InvalidTokenException` | `OrderNotFoundError` (`*Error` in Java is reserved for `java.lang.Error`!) |
| Interface | `PascalCase` **without** `I` prefix | `PaymentGateway`, `OrderRepository` | `IPaymentGateway` |
| Method & local variable | `camelCase` (`verbNoun` for methods) | `findActiveOrders`, `totalAmount` | `FindActiveOrders`, `total_amount` |
| Constant (`static final` and deeply immutable) | `UPPER_SNAKE_CASE`; loggers and mutable static finals stay `camelCase` | `MAX_RETRY_COUNT`; `private static final Logger log` | `maxRetryCount`; renaming `logger` to `LOGGER` as a "fix" |
| Test class | Unit: `<Target>Test` or `<Target>Tests` (Surefire). Integration on Maven: `<Target>IT` (Failsafe, which must be configured or the test never runs) | `OrderServiceTest`, `OrderControllerIT` | `test_order_service.java`; `*IntegrationTest` on Maven defaults: it matches Surefire's `*Test` and runs in the unit phase, so use it only if the build splits tests by tag or custom includes |

### Spring names that change runtime behaviour

- **`Impl` is load-bearing in Spring Data.** A class named
  `<RepositoryInterface>Impl` in a scanned repository package is wired in as that
  repository's custom implementation. Name fragments `<Fragment>Impl` to match
  the fragment interface, and do not name an unrelated adapter
  `OrderRepositoryImpl` (use `JpaOrderStore`).
- **Component simple names must be unique across all scanned packages.** The
  default bean name comes from the simple class name, so
  `order.internal.Mapper` and `billing.internal.Mapper` fail at startup with
  `ConflictingBeanDefinitionException`. Prefix them with the feature
  (`OrderMapper`, `BillingMapper`) or configure
  `FullyQualifiedAnnotationBeanNameGenerator`.

## C# and .NET (ASP.NET Core)

| Artifact | Microsoft official convention | Examples | Avoid |
| --- | --- | --- | --- |
| Namespace | `PascalCase` (`<Company>.<Product>.<Feature>`) | `Acme.Billing.Orders`, `Acme.Billing.Infrastructure` | `acme.billing.orders`, `Acme.Billing.order_items` |
| File name | Matches primary type (`PascalCase.cs`); plural/grouped only for small related records if repo does | `OrderService.cs`, `IOrderRepository.cs` | `order-service.cs`, `order_service.cs` |
| Class / Struct / Record | `PascalCase` noun or noun phrase | `OrderService`, `CreateOrderCommand`, `OrderDto` | `orderService` |
| Interface | **`I` + `PascalCase`** (strong Microsoft convention) | `IOrderRepository`, `IEmailSender`, `IDisposable` | `OrderRepositoryInterface` |
| Controller / Minimal API endpoint group | `<Resource>Controller` or `<Resource>Endpoints` | `OrdersController`, `OrderEndpoints` | `OrderCtrl` |
| Method / Property / Event | `PascalCase` (`VerbNoun` for methods) | `CalculateTotal`, `CreatedAt`, `OrderCreated` | `getOrderById` |
| Async method suffix | Suffix async methods with `Async`, **except MVC controller actions** (see below) and event handlers | `GetByIdAsync`, `SaveChangesAsync` on services and repositories | `GetByIdAsync` as a controller action; mixing `FetchUser` and `CreateUserAsync` in one interface |
| Method parameter & local variable | `camelCase` | `orderId`, `cancellationToken` | `OrderId`, `order_id` |
| Private / internal instance field | `_camelCase`. `s_` / `t_` for static / thread-static is .NET runtime-team style only; use it when `.editorconfig` or neighbouring code already does | `private readonly ILogger _logger;` | `m_logger`, `Logger`; introducing `s_` into a repo that does not use it |
| Constant (any visibility) | `PascalCase` — Microsoft C# guideline mandates `PascalCase` for `public`, `internal`, `private`, and local constants | `private const int MaxPageSize = 100;` | `MAX_PAGE_SIZE` (unless repo explicitly overrides) |
| Exception / Attribute | `<Reason>Exception`, `<Name>Attribute` | `OrderNotFoundException`, `AuthorizeTenantAttribute` | `OrderNotFoundError` |
| Type parameter | `T` or `T<Name>` | `T`, `TResult`, `TEntity` | `ResultT`, `type` |
| Test project / class | `<Project>.Tests`, `<Target>Tests.cs` | `Acme.Billing.Tests`, `OrderServiceTests.cs` | `TestOrderService.cs` |

**MVC strips `Async` from action names by default**, so
`CreatedAtAction(nameof(GetByIdAsync), ...)` does not match a route and link
generation fails at runtime. Name controller actions without the suffix, or use
`[ActionName]`, a named route, or `SuppressAsyncSuffixInActionNames = false`.

Note the key cross-language contrast: **Java** uses `*Exception` and **no `I` prefix** on interfaces; **C#** uses `*Exception` and, by strong convention, an **`I` prefix** on interfaces; **Go** uses `*Error` and **no `I` prefix**; **Python** uses `*Error` and **no `I` prefix**.
