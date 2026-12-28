## Purpose

The whole-set oracle test measures what the provision that governs a question does to the student model's accuracy on all 134 Legal MC items, so that the ceiling of retrieval and the result of BM25 refer to the same items.

## ADDED Requirements

### Requirement: Whole pool, fresh draws
The run SHALL cover the 134 items of MC-101's frozen manifest with arm B on every item and arm O on every item that has at least one provision, two draws each. MC-100's and MC-101's manifests and MC-100's evidence SHALL be checked against their registrations before use.

#### Scenario: Changed earlier evidence
- **WHEN** MC-100's evidence file no longer has the SHA-256 its card registered
- **THEN** building the manifest fails and no request is sent

### Requirement: Evidence of the new items
Provisions of the 78 new items SHALL be extracted by code, verbatim, from stored source pages, as in MC-100. No request SHALL carry the gold, a support label or an agent's rationale. The evidence file SHALL be frozen and its SHA-256 registered before the first request.

#### Scenario: Evidence edited after registration
- **WHEN** the evidence file differs from the registered SHA-256
- **THEN** the frozen-hash gate fails and no request is sent

### Requirement: Items without a provision stay in the denominator
An item without a provision SHALL take its own B score in arm O.

#### Scenario: No governing provision found
- **WHEN** an item is labelled `not_found`
- **THEN** the analysis counts it with a difference of 0 and reports how many items had a provision

### Requirement: Registered whole-set analysis
The analysis SHALL be fixed before data and run once. It SHALL report O against fresh B over the 134 items with a bootstrap interval and a sign-flip p-value, and SHALL claim a whole-set gain only when O's mean exceeds B's and p < 0.05.

#### Scenario: Gain without significance
- **WHEN** O's mean exceeds B's and p is 0.05 or more
- **THEN** the report claims no whole-set gain
