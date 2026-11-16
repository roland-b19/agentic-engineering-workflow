# Mobile app

Pick the end-to-end tool by how the app is built. Detox and Maestro are community tools, so they go through find-or-build-tool's vetting before the install.

| App | Fast checks | End-to-end |
|---|---|---|
| Native iOS (Swift) | SwiftLint if the project uses it, plus XCTest or Swift Testing unit tests | XCUITest |
| React Native | ESLint, `tsc --noEmit` and Jest | Detox |
| Flutter, or one test set for iOS and Android | the framework's analyzer and unit tests (`flutter analyze`, `flutter test`) | Maestro (YAML flows) |

## Native iOS
- **Fast checks:** unit tests for models, view models and logic in a unit-test target. They run without launching the UI.
- **End-to-end:** XCUITest in a UI-test target, one test class per user flow, named after the flow (`CheckoutFlowTests`).
- **Commands:**
  - find a simulator: `xcrun simctl list devices available`
  - fast checks: `xcodebuild test -quiet -scheme <scheme> -destination 'platform=iOS Simulator,name=<device>' -only-testing:<UnitTestTarget>`
  - one flow: the same with `-only-testing:<UITestTarget>/<FlowTests>`
  - full suite: the same without `-only-testing`
  Building for the simulator is slow, so if the unit tests take over a minute, put a faster check in the Stop hook (for example the Swift package's `swift test`) and run the unit tests in the end-to-end tier.
- **Stable tests:** find elements by accessibility identifier (set `accessibilityIdentifier` in the app), wait with `waitForExistence(timeout:)`, never `sleep`, and reset app state with launch arguments in `setUp`.
- **Screenshot tests (opt-in, D-035):** snapshot testing needs a package such as swift-snapshot-testing (community, so it is vetted first). Record baselines on one simulator model and OS version, and name both in the test.

## Detox and Maestro
- One test file per user flow, named after it, as for every stack.
- Find elements by test ID (`testID` in React Native, semantics labels in Flutter), never by on-screen position.
- Use the tool's own waiting (`waitFor(...).toBeVisible()` in Detox; Maestro waits by itself); never fixed sleeps.

## CI
iOS builds and simulators need macOS, so CI needs macOS runners for the iOS end-to-end tier. The fast checks of a React Native or Flutter app also run on Linux.
