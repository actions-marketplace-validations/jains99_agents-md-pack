<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: this file applies to the whole repository. A nested `AGENTS.md` takes precedence for its own subtree.

## Project

ASP.NET Core Web API on .NET 10 with controllers, C# with nullable reference types, EF Core with Npgsql, PostgreSQL 17 and xUnit v3. One API project, organised by feature. Integration tests run against a real PostgreSQL started by Testcontainers.

## Setup

```bash
dotnet tool restore          # installs the pinned dotnet-ef from the tool manifest
dotnet restore
cp .env.example .env         # then set your own local values
docker compose up --build    # API and PostgreSQL
```

The SDK version is pinned in `global.json`. Package versions live in `Directory.Packages.props`, never in a `.csproj`.

## Commands

```bash
dotnet build                              # warnings are errors
dotnet test                               # needs Docker running, starts PostgreSQL
dotnet format --verify-no-changes         # style check, CI runs it too
dotnet ef migrations add AddOrderStatus -p src/Api -o Data/Migrations
dotnet ef database update -p src/Api --connection "$DB_CONNECTION"   # local database only
```

Run `dotnet format` without the flag to fix style, and only on files you touched.

## Layout

- `src/Api/Domain/`: entities and enums. No ASP.NET Core types here.
- `src/Api/Data/`: `DbContext`, entity configurations and migrations.
- `src/Api/<Feature>/`: controllers, services, request and response DTOs for one feature.
- `tests/Api.Tests/`: integration tests through `WebApplicationFactory`.

## Patterns

- Controllers validate, call a service and map the result. Business rules live in the service.
- Pass the `CancellationToken` from the action to every EF Core and I/O call.
- Read queries use `AsNoTracking()` and project to a DTO with `Select`. Never load an entity just to return three fields.
- Every list endpoint is paginated and has a stable `OrderBy`.
- Tenant or owner filtering lives in global query filters on the `DbContext`, not in each controller.
- When two requests can change the same row, use a concurrency token and return 409 on `DbUpdateConcurrencyException`.
- Dates are `DateTimeOffset` in UTC. Money is an integer or `decimal`, never `double`.

## Testing

- Integration tests use PostgreSQL through Testcontainers. Do not replace it with the EF Core in-memory provider: it skips constraints, triggers and real SQL.
- Each test creates its own data with unique identifiers and does not depend on test order.
- A new endpoint needs a success test, a validation failure test and an authorization test.
- An endpoint that returns tenant data needs a test where another tenant asks for it and gets 404.

## Boundaries

- Never return an EF Core entity from a controller. Request and response types are DTOs.
- Migrations are append-only. Never edit or delete one that is already on `main`; add a new one.
- Every error response is `ProblemDetails` or `ValidationProblemDetails`. Never return a plain string or an exception message.
- Never edit `bin/`, `obj/` or `*ModelSnapshot.cs` by hand.
- Never commit `.env`, connection strings or signing keys.
- Never use `IgnoreQueryFilters()` without a comment that says why it is safe.
- Do not add a NuGet package without asking, and check its license first.

## Code Review Rules

- Every query on tenant data goes through the global query filters, and a test proves that another tenant gets 404.
- A model change ships with its migration, and no migration already on `main` was edited or deleted.
- Error responses are `ProblemDetails` and never include exception messages, SQL or connection details.

## Done means

- `dotnet build`, `dotnet test` and `dotnet format --verify-no-changes` pass.
- If the model changed, the migration is in the same change and you read the SQL it generates with `dotnet ef migrations script -p src/Api`.
- New or changed endpoints appear in the OpenAPI document with their error responses.
- The final message lists the commands you ran and anything you could not verify.
