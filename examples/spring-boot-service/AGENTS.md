<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. One Spring Boot service; database migrations in `src/main/resources/db/migration/` are append-only.

## Project

Spring Boot 3 service exposing the orders REST API. Java 21, Gradle (Kotlin DSL) via the wrapper, Spring Web, Spring Data JPA on PostgreSQL, Flyway for migrations. Configuration comes from `application.yml` plus environment variables.

## Setup

```bash
docker compose up -d postgres   # local database on port 5432
./gradlew bootRun --args='--spring.profiles.active=local'
```

## Commands

```bash
./gradlew build                 # compile, test, checks
./gradlew test                  # unit and slice tests
./gradlew test --tests 'com.acme.orders.OrderServiceTest.rejectsNegativeQuantity'
./gradlew integrationTest       # Testcontainers, needs Docker
./gradlew spotlessApply         # format; spotlessCheck runs in CI
./gradlew dependencies --configuration runtimeClasspath
```

## Layout

- `src/main/java/com/acme/orders/api/` controllers and request/response records. No business logic.
- `src/main/java/com/acme/orders/domain/` services and domain types. No Spring Web imports.
- `src/main/java/com/acme/orders/persistence/` JPA entities and repositories.
- `src/main/resources/db/migration/` Flyway scripts named `V<number>__<description>.sql`.
- `src/test/java/` unit and slice tests; `src/integrationTest/java/` Testcontainers tests.

## Patterns

- Constructor injection only. No `@Autowired` on fields.
- Request and response bodies are Java records validated with Jakarta Validation annotations.
- Controllers return DTOs, never JPA entities.
- Transactions are declared on service methods with `@Transactional`, not on controllers or repositories.
- Errors map to RFC 9457 problem details in one `@RestControllerAdvice`.

## Testing

- Services: plain JUnit 5 and Mockito, no Spring context.
- Controllers: `@WebMvcTest` slices with `MockMvc`.
- Repositories and migrations: `./gradlew integrationTest` against a real PostgreSQL in Testcontainers. Never H2.
- Every bug fix starts with a failing test.

## Boundaries

- Never edit a Flyway migration that has been merged. Add a new `V<next>__*.sql` instead.
- Never commit secrets to `application*.yml`; use environment variables and `${...}` placeholders.
- Do not upgrade the Spring Boot plugin version or Java toolchain in `build.gradle.kts` as part of a feature change.
- Do not call `./gradlew` with `--offline` or edit `gradle/wrapper/` files.

## Code Review Rules

- An already merged Flyway migration is never edited; add a new `V<next>__*.sql` file instead.
- Controllers return DTOs, never JPA entities, and request validation lives on the input records.
- Transactions are declared on service methods, never on controllers or repositories.

## Done means

1. `./gradlew build` passes, including `spotlessCheck`.
2. `./gradlew integrationTest` passes if you touched persistence or migrations.
3. New endpoints have a `@WebMvcTest` covering a success and a 4xx case.
4. A new migration runs cleanly on an empty database and on the previous schema.
