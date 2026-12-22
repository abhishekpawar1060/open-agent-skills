# Java (Spring Boot) and C# (.NET) naming conventions

Use this reference when naming or reviewing packages/namespaces, classes,
interfaces, records, methods, fields, and Spring Boot or ASP.NET Core endpoints
and services.

## Hard rules vs. team conventions

- **Compiler / language requirements:**
  - In **Java**, a `public` top-level class/interface/record/enum **must** live
    in a `.java` file with the exact same `PascalCase` name (`UserService.java`).
    Package names must match their directory hierarchy.
  - In **C# (.NET)**, file-scoped namespaces and type names follow Microsoft
    Framework Design Guidelines (`PascalCase` namespaces, classes, records,
    properties, and methods; `I`-prefixed interfaces).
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
| Constant (`static final`) | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT` | `maxRetryCount` |
| Test class | `<Target>Test` (unit), `<Target>IT` or `*IntegrationTest` | `OrderServiceTest`, `OrderControllerIT` | `test_order_service.java` |

## C# and .NET (ASP.NET Core)

| Artifact | Microsoft official convention | Examples | Avoid |
| --- | --- | --- | --- |
| Namespace | `PascalCase` (`<Company>.<Product>.<Feature>`) | `Acme.Billing.Orders`, `Acme.Billing.Infrastructure` | `acme.billing.orders`, `Acme.Billing.order_items` |
| File name | Matches primary type (`PascalCase.cs`); plural/grouped only for small related records if repo does | `OrderService.cs`, `IOrderRepository.cs` | `order-service.cs`, `order_service.cs` |
| Class / Struct / Record | `PascalCase` noun or noun phrase | `OrderService`, `CreateOrderCommand`, `OrderDto` | `orderService` |
| Interface | **`I` + `PascalCase`** (mandatory Microsoft guideline) | `IOrderRepository`, `IEmailSender`, `IDisposable` | `OrderRepositoryInterface` |
| Controller / Minimal API endpoint group | `<Resource>Controller` or `<Resource>Endpoints` | `OrdersController`, `OrderEndpoints` | `OrderCtrl` |
| Method / Property / Event | `PascalCase` (`VerbNoun` for methods) | `GetOrderByIdAsync`, `CreatedAt`, `OrderCreated` | `getOrderById` |
| Async method suffix | Append `Async` when both sync & async variants exist (or follow repo policy; omit if exclusively async per Microsoft Web API guidance if repo does) | `GetByIdAsync`, `SaveChangesAsync` | Mixing `FetchUser` and `CreateUserAsync` inconsistently in the same interface |
| Method parameter & local variable | `camelCase` | `orderId`, `cancellationToken` | `OrderId`, `order_id` |
| Private / internal instance field | `_camelCase` (Microsoft runtime / analyzer default); `s_camelCase` for private `static` fields | `private readonly ILogger _logger;`, `private static int s_count;` | `m_logger`, `Logger` |
| Constant (any visibility) | `PascalCase` — Microsoft C# guideline mandates `PascalCase` for `public`, `internal`, `private`, and local constants | `private const int MaxPageSize = 100;` | `MAX_PAGE_SIZE` (unless repo explicitly overrides) |
| Exception / Attribute | `<Reason>Exception`, `<Name>Attribute` | `OrderNotFoundException`, `AuthorizeTenantAttribute` | `OrderNotFoundError` |
| Type parameter | `T` or `T<Name>` | `T`, `TResult`, `TEntity` | `ResultT`, `type` |
| Test project / class | `<Project>.Tests`, `<Target>Tests.cs` | `Acme.Billing.Tests`, `OrderServiceTests.cs` | `TestOrderService.cs` |

Note the key cross-language contrast: **Java** uses `*Exception` and **no `I` prefix** on interfaces; **C#** uses `*Exception` and **requires `I` prefix** on interfaces; **Go** uses `*Error` and **no `I` prefix**; **Python** uses `*Error` and **no `I` prefix**.
