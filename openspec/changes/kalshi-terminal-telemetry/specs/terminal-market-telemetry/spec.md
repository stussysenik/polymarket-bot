## ADDED Requirements

### Requirement: Terminal Snapshot Rendering
The system SHALL render market telemetry into deterministic terminal text blocks that are readable in plain ANSI and non-ANSI terminals.

#### Scenario: Render snapshot for one market
- **WHEN** a market snapshot is provided with ticker, title, and price fields
- **THEN** rendering output includes those fields in a fixed label order
- **THEN** output is printable as plain text without external UI frameworks

### Requirement: Open Market Ingestion
The system SHALL fetch open markets from Kalshi demo API and normalize response entries into compact internal snapshot records.

#### Scenario: Fetch and normalize open markets
- **WHEN** the ingestion call succeeds with market rows
- **THEN** each row is normalized with ticker, title, yes/no ask, and close time
- **THEN** caller can request a bounded limit of rows

#### Scenario: Handle malformed market payload
- **WHEN** API response body is missing required structure
- **THEN** ingestion returns a structured error instead of crashing

### Requirement: Telemetry CLI Commands
The system SHALL expose CLI commands for listing current markets and watching periodic telemetry updates.

#### Scenario: List markets once
- **WHEN** user runs markets command with a limit
- **THEN** CLI prints a formatted table snapshot and exits successfully

#### Scenario: Watch markets for fixed iterations
- **WHEN** user runs watch command with interval and iteration count
- **THEN** CLI refreshes telemetry output per interval and exits after requested iterations
