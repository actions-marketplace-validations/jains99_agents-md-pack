<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole Flutter project. Platform folders (`android/`, `ios/`) are touched only when a plugin requires it.

## Project

Flutter app with Riverpod for state, go_router for navigation and freezed models. Features are self-contained under `lib/features/<feature>/`. Backend access goes through `lib/core/api`.

## Setup

```bash
flutter pub get
flutter gen-l10n
flutter run --flavor dev
```

## Commands

```bash
flutter analyze          # zero issues, treat warnings as errors
flutter test             # unit and widget tests
dart format --set-exit-if-changed lib test
```

## Layout

- `lib/features/<feature>/data/`: repositories and API clients.
- `lib/features/<feature>/domain/`: models and business rules.
- `lib/features/<feature>/presentation/`: widgets, screens, providers.
- `lib/core/`: routing, theme, api client, shared widgets.
- `test/` mirrors `lib/`.

## Patterns

- Riverpod providers are declared in the feature's `presentation/providers.dart`. No global mutable state, no singletons.
- Widgets stay dumb: no API calls, no business logic. They read providers and render.
- After an `await` that touches `BuildContext`, check `mounted` before using context.
- Navigation only through go_router named routes; no `Navigator.push` in feature code.
- Models are immutable with freezed; run `dart run build_runner build --delete-conflicting-outputs` after changing them and commit the generated files.
- Strings go through the l10n arb files. No hardcoded user-facing text.

## Testing

- Widget test for every new screen: renders, shows loading, shows error state.
- Unit tests for repository parsing and business rules.
- Golden tests only where a pixel change is intentional; update with `flutter test --update-goldens` and review the diff.

## Boundaries

- Never edit `lib/l10n/*.dart` generated localization files or `*.g.dart`/`*.freezed.dart` by hand.
- Do not change `pubspec.yaml` versions without asking; plugin upgrades break platform builds.
- Do not touch `android/` or `ios/` unless the task is explicitly about platform integration.
- Never commit secrets or `google-services.json` for release builds.

## Code Review Rules

- No `BuildContext` is used across an `await` gap without a `mounted` check first.
- Widgets do not call APIs or hold business logic; state lives in Riverpod providers.
- Generated files such as `*.g.dart`, `*.freezed.dart` and l10n output are regenerated with their tool, never edited by hand.

## Done means

- `flutter analyze` reports no issues.
- `flutter test` passes, including new widget tests for every new screen.
- The feature works in the dev flavor on one real device or emulator, with the loading and error states checked.
- No hardcoded strings in the diff.
