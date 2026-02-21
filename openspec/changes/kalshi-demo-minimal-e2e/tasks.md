## 1. Layer 1 - Auth Signing (Gate 1)

- [x] 1.1 Create module scaffolding for auth, payload, execution, and CLI entrypoint
- [x] 1.2 Implement RSA key loading and Kalshi auth header generation (`timestamp + method + path`)
- [x] 1.3 Add unit tests for header structure, timestamp format, and signature output type
- [x] 1.4 Run Layer 1 tests and fix failures before proceeding

## 2. Layer 2 - Payload Validation (Gate 2)

- [x] 2.1 Implement deterministic limit order payload builder with strict input validation
- [x] 2.2 Add unit tests for valid payload construction and invalid input rejection
- [x] 2.3 Run Layer 2 tests (including Layer 1 regressions) and fix failures before proceeding

## 3. Layer 3 - Demo Execution + CLI (Gate 3)

- [x] 3.1 Implement execution client that submits validated payload to demo endpoint and returns status + JSON body
- [x] 3.2 Implement minimal CLI to load env config and place one order
- [x] 3.3 Add tests for execution success/error handling with mocked transport
- [x] 3.4 Run full test suite and confirm all gates pass
