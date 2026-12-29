# Node.js backend naming conventions (NestJS, Express, Fastify, Hono)

Use this reference when naming or reviewing Node.js / TypeScript backend
files, folders, modules, controllers, services, DTOs, middleware, routes, and
ORM integration layers (Prisma / Drizzle).

## Hard rules vs. team conventions

- **Framework conventions:** NestJS CLI and module architecture strongly rely
  on dot-suffixed `kebab-case` filenames (`*.controller.ts`, `*.service.ts`,
  `*.module.ts`). Express, Fastify, and Hono do not enforce a file layout, so
  match the existing repository convention (`kebab-case.ts` vs `camelCase.ts`)
  and keep it uniform across all modules.
- **Greenfield default:** lowercase `kebab-case` paths, because import casing must
  match the file exactly on Linux. This is not a TypeScript rule; keep
  `camelCase.ts` where the repo uses it.
- **Out of scope:** SQL/MongoDB schema, table, and index names inside Prisma
  `@@map` or Drizzle `pgTable("...")` are database-object conventions.

## NestJS file and class conventions

| Role | Filename (`kebab-case`) | Exported class (`PascalCase`) |
| --- | --- | --- |
| Module | `<feature>.module.ts` | `<Feature>Module` (`UsersModule`) |
| Controller | `<feature>.controller.ts` | `<Feature>Controller` (`UsersController`) |
| Service | `<feature>.service.ts` | `<Feature>Service` (`UsersService`) |
| Repository / Store | `<feature>.repository.ts` | `<Feature>Repository` (`UsersRepository`) |
| DTO | `<action>-<entity>.dto.ts` or `<entity>-<role>.dto.ts` | `CreateUserDto`, `UserResponseDto` |
| Entity / Domain model | `<entity>.entity.ts` | `User` (or `UserEntity` if disambiguating) |
| Guard | `<purpose>.guard.ts` | `JwtAuthGuard`, `RolesGuard` |
| Pipe | `<purpose>.pipe.ts` | `ParseObjectIdPipe`, `ValidationPipe` |
| Interceptor | `<purpose>.interceptor.ts` | `LoggingInterceptor`, `TimeoutInterceptor` |
| Exception Filter | `<purpose>.filter.ts` | `HttpExceptionFilter` |
| Middleware | `<purpose>.middleware.ts` | `RequestIdMiddleware` |
| Custom Decorator | `<name>.decorator.ts` | `CurrentUser`, `Roles` |
| Gateway / Resolver / GraphQL input / Interface | `events.gateway.ts`, `users.resolver.ts`, `create-user.input.ts`, `user.interface.ts` | `EventsGateway`, `UsersResolver`, `CreateUserInput`, `User` |
| Unit / E2E test | `<feature>.<role>.spec.ts` (`users.service.spec.ts`) / `<feature>.e2e-spec.ts` | — |

- Organize NestJS code by feature directory (`src/users/users.module.ts`,
  `src/users/dto/create-user.dto.ts`), not giant shared `src/controllers/` and
  `src/services/` buckets.
- Avoid `I` prefixes on TypeScript interfaces unless an existing codebase uses
  them; use `<Role>Port` or `<Role>` with DI tokens (`USER_REPOSITORY`) instead.

## Express, Fastify, and Hono conventions

When working in lightweight TypeScript HTTP services without NestJS:

| Artifact | Recommended pattern | Examples | Notes |
| --- | --- | --- | --- |
| Feature or layer folder | `kebab-case` | `src/routes/`, `src/middleware/`, `src/services/` | Match feature-based vs layered layout already in repo. |
| Route module | `<resource>.routes.ts` (or `<resource>.ts` in `routes/`) | `orders.routes.ts`, `health.routes.ts` | Export a named router/plugin (`ordersRouter` / `ordersRoutes`). |
| Handler / Controller | `<resource>.handler.ts` or `<resource>.controller.ts` | `createOrderHandler` or `ordersController` | Name handler functions as `<verb><Resource>`. |
| Fastify plugin | `<capability>.plugin.ts` | `auth.plugin.ts`, `swagger.plugin.ts` | Wrap with `fastify-plugin` when encapsulating shared hooks/decorators. |
| Middleware | `<purpose>.middleware.ts` | `authenticate.middleware.ts`, `error-handler.middleware.ts` | Keep middleware functions verb-oriented (`requireAuth`, `handleErrors`). |
| Validation schema (Zod / TypeBox) | `<entity>.schema.ts` | `createOrderSchema`, `CreateOrderInput` | Distinguish runtime schema (`*Schema`) from inferred TS type (`*Input` / `*Dto`). |
| Custom Error class | `<Reason>Error` in `errors.ts` or `<domain>.errors.ts` | `AppError`, `NotFoundError`, `ValidationError` | Always extend `Error` and end in `Error`. |

## Prisma and Drizzle integration files

- **Prisma:** Keep schema in `prisma/schema.prisma` (or `prisma/schema/*.prisma`
  with multi-file Prisma schemas). Wrap `PrismaClient` in `prisma.service.ts`
  (`PrismaService`) or `src/db/prisma.ts` (`prisma` singleton). Name TypeScript
  domain types distinctly from Prisma generated types only when transforming at
  the boundary.
- **Drizzle:** Place connection and schema files under `src/db/` (e.g.,
  `src/db/index.ts`, `src/db/schema.ts`, or `src/db/schema/<domain>.ts`). Name
  exported Drizzle table variables in `camelCase` (`orderItems`, `users`) to
  match TypeScript idioms while mapping to `snake_case` SQL table/column names.
