## ADDED Requirements

### Requirement: Authenticated Header Generation
The system SHALL generate Kalshi-compatible authentication headers for each request using RSA-PSS SHA256 over the message `timestamp + method + path`.

#### Scenario: Generate valid header set
- **WHEN** a caller requests headers for `POST` and `/portfolio/orders`
- **THEN** the result includes `KALSHI-ACCESS-KEY`, `KALSHI-ACCESS-SIGNATURE`, and `KALSHI-ACCESS-TIMESTAMP`
- **THEN** the timestamp is millisecond epoch string format

### Requirement: Deterministic Order Payload Validation
The system SHALL validate and build a limit order payload with required fields before sending any network request.

#### Scenario: Build valid YES order payload
- **WHEN** a caller provides ticker, count, and yes price within expected bounds
- **THEN** the payload includes `action`, `client_order_id`, `count`, `side`, `ticker`, `type`, and `yes_price`
- **THEN** `type` is set to `limit`

#### Scenario: Reject invalid payload input
- **WHEN** required fields are missing or invalid (for example empty ticker or non-positive count)
- **THEN** payload construction fails with a validation error
- **THEN** no network request is attempted

### Requirement: Demo Order Submission
The system SHALL submit validated limit orders to the Kalshi demo trade API and surface status code plus response body.

#### Scenario: Successful demo order submission
- **WHEN** the HTTP request succeeds
- **THEN** the call returns the status code and parsed JSON response

#### Scenario: HTTP failure handling
- **WHEN** the HTTP client returns a transport or non-JSON error
- **THEN** the call returns a structured execution error without crashing the process
