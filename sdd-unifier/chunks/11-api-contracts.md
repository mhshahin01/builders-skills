<!--
CHUNK: 11
TITLE: Service Integration API Contracts
PROJECT: [Project Name]
VERSION: [X.X]
DEPENDS_ON: 02 (ecosystem: IAM, gateway), 05 (sequences), 07 (§11.6 security defaults), 08 (§12 integrations), 09 (services), 12 (roles and permission tokens), 13a+ (per-service API lists)
PART OF: SDD - [Project Name]
PURPOSE: The API contract registry for every synchronous domain or provider integration (standard operational infrastructure is not one: SKILL.md step 6a): service-to-service calls, module-to-module port calls in a modular monolith or hybrid core, outbound calls from a service to an external system, and inbound calls from an external system into a service (callbacks, webhooks). Each HTTP contract states the URI, headers, body, responses, error codes, security, and auth, and each in-process port contract its port interface, operation, DTOs, raised errors, permission token, and behaviour (idempotency and transaction), so both sides implement the same contract with zero drift.
CONTRACT_RULE: This chunk is canonical for integration API contracts. Each per-service chunk (13x) lists an HTTP endpoint in its "List of APIs", or an in-process port call in its Integrations table, with the API ID and a link here; it never restates the headers, body, or error codes. Event contracts stay in chunk 10; roles and permission tokens stay in chunk 12 and are referenced here verbatim.
EXTERNAL_RULE: A contract whose other side is an external system is `TBD - external` until the user supplies the provider's API documentation. Provider-owned fields (URI, headers, body, responses, error codes, auth scheme) are written as `TBD` with the marker `**[TBD - EXTERNAL: ...]**`, never invented. Our-side policy (timeout, retries, circuit breaker, fallback, where credentials are stored) comes from §12 and is filled. So do two our-side facts: the stand-in used until the documentation arrives (a fixture, an emulator, or the provider's sandbox), and the gate by which the provider facts are needed (a source BRD phase, or the §2.2 phasing boundary; never a tracker slice or a roadmap date). A gate no source states is a [NEEDS CLARIFICATION: ...] marker. An imported eco-system file is provider documentation for the fields it states: SKILL.md step 3c item 8 says how a contract is filled from it, what it cites as its Source document, and when it becomes `Defined`.
-->

# 15. Service Integration API Contracts

> **What this chunk is.** One contract block per synchronous domain or provider integration API (`API-NN`; standard operational infrastructure is out of scope, §15.1), with everything an implementer on either side needs: endpoint, security, headers, parameters, body, responses, error codes, and behaviour (idempotency, timeouts, retries). Internal contracts are fully defined here. External contracts are placeholders marked `TBD - external` for the user to complete from the provider's documentation.
>
> **What this chunk is not.** It does not list client-facing endpoints that no other service, external party, or client of another team calls (those stay in each service's "List of APIs" in chunks 13x and in the OpenAPI specs, §21). It does not hold event contracts (§14, chunk 10).

---

## 15.1 Contract Conventions (platform defaults)

API-NN covers domain/provider integrations, including internal business ports. Standard operational database, Vault and IAM client/admin/token operations are infrastructure configuration in ecosystem/security/operations, not API-NN contracts. A custom business integration cannot claim that exemption.

<!-- Record the infrastructure boundary and its source; keep real domain/provider integrations in the contract coverage matrix. -->

<!-- Stated once here; every contract block inherits them and lists only its deviations. Values come from §6 (ecosystem), §11.6 (security defaults), and the doctrine. Missing value -> [NEEDS CLARIFICATION: ...]. -->

| Concern | Platform default | Source |
|---------|------------------|--------|
| URI pattern | `/v{major}/[resource]` (URI-prefix versioning; a breaking change is a new major version, never an in-place change) | §9 principles, platform doctrine |
| Transport | [e.g., TLS 1.2+ everywhere; mTLS inside the mesh] | §6, §11.6 |
| Internal authentication | [e.g., OAuth2 client credentials issued by the platform IAM; service identity per service] | §6 IAM row, §11.6 |
| Authorization | Per contract type (table below): a permission token from §16 on internal and Client inbound contracts; the provider's scheme on external ones | §16 (chunk 12) |
| Tenant context | Carried on every call ([header or token claim]) | §11.2 |
| Correlation | Carried on every call and propagated downstream ([header name]); W3C trace context for tracing | §11.4 |
| Idempotency | `Idempotency-Key` header required on every write a client may retry; a write that touches money, wallet, notifications, or an external provider always requires it and is never excluded. Every consumer dedupes on `(consumer, event_id)` (§14.2.1). A route excluded from the key, with its own duplicate guard, is named in the owning LLD | §9 principles, platform doctrine |
| Request body policy | Default cap [e.g., 1 MB per JSON body]; upload limits [per part, per request, part count, allowed media types]; a route that needs another limit declares it in its contract's Behaviour table (a client-facing endpoint: a note on its `13x` List of APIs row), with the reason; a body or part over its size cap is refused with the 413 codes below, and a part count or media type outside the policy with 400 `VALIDATION_FAILED` | §11.6, platform doctrine |
| Content type | `application/json`; errors as `application/problem+json` | - |
| Date and time | ISO-8601, UTC | §6 ecosystem rules |
| IDs | UUIDv7 | §6 ecosystem rules |
| Error model | RFC 9457 Problem Details with an `errorCode` extension (standard codes in the table below); an Internal (in-process) contract raises typed errors carrying the same `errorCode` | Platform doctrine (RFC 9457) |
| Resilience | Timeouts, retries with exponential backoff and jitter, circuit breaker, and bulkhead per downstream; values per contract, from §12 for external systems | Platform doctrine; §12 for external systems |
| Sync chain depth | At most one synchronous hop between services; a deeper chain is a design defect, flagged in §15.5 | §9 principles, platform doctrine |

### Authorization by contract type

<!-- One row per §15.2 Type. SKILL.md step 6a checks the token of every Internal, Internal (in-process), and Client inbound contract against chunk 12. -->

| Type | Authorization value | §16 permission token |
|------|---------------------|----------------------|
| Internal | A permission token from §16, verbatim, checked by the provider | Required |
| Internal (in-process) | A permission token from §16, verbatim, checked at the port | Required |
| External outbound | None on our side: the provider authorizes the call with its own scheme (the Authentication row, `TBD` until the provider documentation is supplied) | None |
| External inbound | Our endpoint verifies the provider's signature or auth scheme (callback, webhook), `TBD - external` until the provider documentation is supplied | None |
| Client inbound | A client that another team builds (web pages, a mobile app) calls our endpoint for a signed-in user: a permission token from §16, verbatim, that the user's role holds, checked on the user's access token | Required |

### Standard headers

| Header | Direction | Required | Format / example | Purpose |
|--------|-----------|----------|------------------|---------|
| `Authorization` | Request | Yes | `Bearer <token>` | Caller authentication |
| `Content-Type` | Request, Response | With a body | `application/json` | Body format |
| `Accept` | Request | Yes | `application/json` | Response format |
| [Correlation header, e.g. `X-Correlation-Id`] | Request, Response | Yes | UUID | End-to-end correlation |
| [Tenant header, e.g. `X-Tenant-Id`] | Request | [Yes / No if carried in the token] | UUIDv7 | Tenant context |
| `Idempotency-Key` | Request | On the writes the Idempotency row names | UUID | Safe retries |
| `traceparent` | Request | Yes | W3C trace context | Distributed tracing |

### Standard error codes

<!-- Every contract uses these; a contract adds its own domain codes in its Error codes table. The HTTP status column applies only when a call crosses HTTP. The ORIGIN_REFUSED row applies only when browser clients authenticate with a cookie or session (an Origin or CSRF check); a token-only API removes it. -->

| HTTP status | `errorCode` | Meaning | Retryable | Consumer action |
|-------------|-------------|---------|-----------|-----------------|
| 400 | `VALIDATION_FAILED` | Request fails schema or field validation | No | Fix the request; `errors[]` lists each field |
| 401 | `UNAUTHENTICATED` | Missing or invalid credentials | No (refresh token once) | Obtain a new token, retry once |
| 403 | `FORBIDDEN` | Caller lacks the permission token | No | Do not retry; raise an alert |
| 403 | `ORIGIN_REFUSED` | Request origin is not allowed (Origin or CSRF check) | No | Do not retry; send from an allowed origin with the CSRF token |
| 404 | `NOT_FOUND` | Resource does not exist for this tenant | No | Handle as a business outcome |
| 405 | `METHOD_NOT_ALLOWED` | HTTP method not supported on this URI | No | Fix the call; `Allow` lists the methods |
| 409 | `CONFLICT` | State conflict or idempotency key reused with a different body | No | Re-read state; never reuse a key for a new request |
| 413 | `PAYLOAD_TOO_LARGE` | Request body exceeds the route's cap (Request body policy) | No | Reduce the body; do not retry as is |
| 413 | `PART_TOO_LARGE` | One upload part exceeds its limit (Request body policy) | No | Reduce or split the part; do not retry as is |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Request `Content-Type` is not one the operation accepts | No | Send a supported content type |
| 422 | `BUSINESS_RULE_VIOLATION` | Valid request that breaks a domain rule | No | Surface the domain error |
| 429 | `RATE_LIMITED` | Caller exceeded its limit | Yes, after `Retry-After` | Back off |
| 500 | `INTERNAL_ERROR` | Unexpected provider failure | Yes (idempotent calls only) | Retry with backoff, then circuit-break |
| 503 | `UNAVAILABLE` | Provider temporarily unavailable | Yes | Retry with backoff, then fallback |
| 504 | `UPSTREAM_TIMEOUT` | Provider's own dependency timed out | Yes (idempotent calls only) | Retry with backoff, then fallback |

---

## 15.2 Contract Index

<!-- One row per API-NN. Type: Internal (service -> service over HTTP), Internal (in-process) (module -> module through a port, in a modular monolith or hybrid: architecture-questionnaire.md § Effect on the SDD), External outbound (service -> external system), External inbound (external system -> service), Client inbound (a client that another team builds, with a signed-in user -> service). Method & URI: an Internal (in-process) contract shows its port operation (`[ProviderPort].[operation]`) instead, never an invented URI. Status: Defined / TBD - external / Flagged (see §15.5). Use case ref (derive-from-BRD): the BRD use cases the call serves, each as a link to its BRD heading (brd-to-sdd.md § Use-case traceability), or "-" for a call that serves no use case; §7.3 reads its APIs column from here. Callers: the Consumer (caller) cell lists every consumer of the API-NN, separated by `, `. The list is derived from the §7.3 rows and the BRD use case steps that need the capability, never from the contract's own text or the Integrations tables alone. A consumer that needs the capability and is missing from the cell is a gap, flagged in §15.5. -->

| API ID | Operation | Consumer (caller) | Provider (callee) | Type | Method & URI | Integration ref | Use case ref | Status |
|--------|-----------|-------------------|-------------------|------|--------------|-----------------|--------------|--------|
| API-01 | [Operation] | [Service] | [Service] | Internal | `[METHOD] /v1/[path]` | [13x § Integrations] | [[KEY/UC-NN](BRD link) / -] | Defined |
| API-02 | [Operation] | [Service] | [External system] | External outbound | TBD | [INT-NN] | [[KEY/UC-NN](BRD link) / -] | TBD - external |
| API-03 | [Operation] | [Module] | [Module] | Internal (in-process) | `[ProviderPort].[operation]` | [13x § Integrations] | [[KEY/UC-NN](BRD link) / -] | Defined |

---

## 15.3 Contract Details

### API-01: [Operation name] ([Consumer] -> [Provider])

- **Type:** Internal
- **Purpose:** [One sentence; link the use case ([KEY/UC-NN](BRD link)) and the service Integrations row.]
- **Status:** Defined

**Endpoint**

| Method | URI | Version | Request content type | Response content type |
|--------|-----|---------|----------------------|-----------------------|
| [POST] | `/v1/[path]/{[id]}` | v1 | `application/json` | `application/json` |

**Security and auth**

| Aspect | Value |
|--------|-------|
| Transport | [Per §15.1, or deviation] |
| Authentication | [Per §15.1, or deviation] |
| Authorization | [Permission token from §16, verbatim] |
| Tenant context | [Per §15.1; tenant isolation rule the provider enforces] |
| Data classification | [e.g., contains PII: masked in logs] |

**Request headers** (in addition to the standard headers)

| Header | Required | Format / example | Notes |
|--------|----------|------------------|-------|
| [Header] | [Yes / No] | [Format] | [Notes] |

**Path and query parameters**

| Name | In | Type | Required | Constraints | Description |
|------|----|------|----------|-------------|-------------|
| [id] | path | UUIDv7 | Yes | - | [Description] |

**Request body**

<!-- Field rule: every datum the operation needs is a named field, for each value of an enum that selects behaviour (a command variant) too; a description in prose in place of fields is not a contract. Each Description names where the caller gets the value: a stored column, an event field, or a caller input. -->

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| [field] | [string] | [Yes] | [e.g., max 64, enum] | [Description] |

```json
{
  "[field]": "[value]"
}
```

**Responses**

| Status | Meaning | Body | Response headers |
|--------|---------|------|------------------|
| [201] | [Created] | [Schema name / fields below] | [e.g., `Location`] |

```json
{
  "[field]": "[value]"
}
```

**Error codes** (standard codes from §15.1 apply; list only the codes this operation returns and its domain codes)

| HTTP status | `errorCode` | When | Retryable | Consumer action |
|-------------|-------------|------|-----------|-----------------|
| [422] | [DOMAIN_CODE] | [Condition] | [No] | [Action] |

**Behaviour**

| Aspect | Value |
|--------|-------|
| Idempotency | [Key required? Dedup window; replay returns the original response] |
| Timeout (consumer side) | [ms] |
| Retries and backoff | [e.g., 3 attempts, exponential with jitter, idempotent failures only] |
| Circuit breaker / bulkhead | [Thresholds] |
| Rate limit | [Limit per caller] |
| Request body limit | [Per §15.1 Request body policy / deviation and reason] |
| Pagination | [Not applicable / cursor-based] |
| Fallback when unavailable | [Behaviour] |
| Source document | [Not applicable for an internal contract. A Defined external contract: link the provider's API documentation, or the eco-system file section the fields were filled from] |

---

### API-02: [Operation name] ([Service] -> [External system])

- **Type:** External outbound
- **Purpose:** [One sentence; link the use case ([KEY/UC-NN](BRD link)) and INT-NN in §12.]
- **Status:** TBD - external

**[TBD - EXTERNAL: update from the [Provider] API documentation: URI, version, headers, request body, responses, error codes, and authentication scheme.]**

| Aspect | Value |
|--------|-------|
| Method and URI | TBD |
| Version | TBD |
| Authentication | TBD (provider scheme) |
| Request headers | TBD |
| Request body | TBD |
| Responses | TBD |
| Error codes | TBD (map each provider error to a platform `errorCode` once known) |
| Credentials storage | [From §6 secrets row, e.g., secret per tenant in the secrets manager] |
| Timeout, retries, circuit breaker | [From §12 INT-NN] |
| Fallback when unavailable | [From §12 INT-NN] |
| Stand-in until supplied | [Fixture / emulator / provider sandbox, and what it covers] |
| Needed by | [Source BRD phase, or the §2.2 phasing boundary (EXTERNAL_RULE) / [NEEDS CLARIFICATION: ...]] |
| Source document | TBD (link the provider's API documentation, or the eco-system file section the fields were filled from, once supplied) |

---

### API-03: [Operation name] ([Consumer module] -> [Provider module])

- **Type:** Internal (in-process)
- **Purpose:** [One sentence; link the use case ([KEY/UC-NN](BRD link)) and the module Integrations row.]
- **Status:** Defined

<!-- Modular monolith or hybrid core: a module-to-module call through a port (architecture-questionnaire.md § Effect on the SDD). It never crosses HTTP, so it has no method, URI, headers, or HTTP status; SKILL.md step 6a checks the fields below instead. -->

**Port and authorization**

| Aspect | Value |
|--------|-------|
| Port interface | `[ProviderPort]` |
| Operation | `[operation]` |
| Request DTO | `[RequestDto]` |
| Response DTO | `[ResponseDto]` |
| Authorization | [Permission token from §16, verbatim, checked at the port] |
| Tenant context | [Per §15.1; carried in the call context] |

**DTO fields**

<!-- The field rule of the API-01 Request body applies to each request DTO. -->

| DTO | Field | Type | Required | Constraints | Description |
|-----|-------|------|----------|-------------|-------------|
| `[RequestDto]` | [field] | [string] | [Yes] | [e.g., max 64, enum] | [Description] |
| `[ResponseDto]` | [field] | [string] | [Yes] | - | [Description] |

**Errors raised** (typed errors carrying the §15.1 `errorCode`; list only the errors this operation raises and its domain codes; no HTTP status)

| Error | `errorCode` | When | Retryable | Consumer action |
|-------|-------------|------|-----------|-----------------|
| `[DomainError]` | [DOMAIN_CODE] | [Condition] | [No] | [Action] |

**Behaviour**

| Aspect | Value |
|--------|-------|
| Idempotency | [The idempotency key, and what a repeated call returns] |
| Transaction | [Joins the caller's transaction / Runs in its own transaction] |

<!-- Repeat a contract block for each API-NN. External inbound contracts (callbacks, webhooks) follow the same TBD rule for provider-owned fields; our side (endpoint path, signature verification, idempotency, replay protection) is defined when the provider's scheme is known. They carry no §16 permission token (§15.1 Authorization by contract type). -->

---

## 15.4 Coverage Matrix

<!-- Every synchronous domain/provider integration has an API-NN and coverage row; sources are §12, §8.5 and per-service Integrations. Apply the §15.1 operational infrastructure boundary. Custom business interfaces are never exempt. -->

| Source | Item | API ID(s) | Covered |
|--------|------|-----------|---------|
| §12 | [INT-NN - System] | [API-NN] | [Yes / No: flagged in §15.5] |
| §8.5 | [Sequence name, step N] | [API-NN] | [Yes / No] |
| §17.X | [Service - Integrations row] | [API-NN] | [Yes / No] |

---

## 15.5 Consistency Notes & Drift Register

<!-- Divergences between this chunk and chunks 08, 13x (List of APIs), or 12 (permission tokens), and any synchronous chain deeper than one hop. A divergence fixed during reconciliation is not listed; a listed row keeps Status `Open` until it is fixed, then `Fixed in vX.X` (SKILL.md step 6a). -->

| # | Where | Divergence | Status |
|---|-------|------------|--------|
| [1] | [API-NN vs §17.X List of APIs] | [e.g., URI differs] | [Open / Fixed in vX.X] |

---

## 15.6 External Contracts Awaiting the User

<!-- A view of the TBD - external contracts, so the user knows what to supply. Derived from §15.2 Status; the contract blocks stay the single home of the fields. A contract that an eco-system file filled in part lists only the fields still TBD. Stand-in and Needed by are read from the contract block's rows of the same names. -->

| API ID | Provider | Fields still TBD | Document needed from the user | Stand-in until supplied | Needed by (BRD phase) |
|--------|----------|------------------|-------------------------------|-------------------------|-----------------------|
| [API-02] | [External system] | [URI, headers, body, error codes, auth] | [Provider API reference / sandbox guide] | [Fixture / emulator / sandbox] | [BRD phase / §2.2 boundary] |

<!-- MASTER: [project-slug]-sdd-master.md | PREV: 10-events-hub.md | NEXT: 12-centralized-user-roles.md -->
