# ADR - Architectural Decision Record

## Context

The assignment requires a remote HTTP API that returns events for a date range using cursor-based pagination with support for filtering.

The implementation must:

- use a database
- support stable cursor pagination
- avoid Hibernate/JPA
- support filtering by:
  - category
  - city
  - tags
- prevent duplicate or missing records across pages

The dataset contains:
- nested location data
- arrays of tags
- many events sharing the same `start_time`

---

# Decision 1: Spring Boot

## Decision

Spring Boot was selected for the HTTP API implementation.

## Rationale

Spring Boot provides:

- fast REST endpoint development
- embedded Tomcat server
- built-in dependency injection
- strong JDBC support
- easy integration testing

This allowed the implementation to focus on pagination correctness rather than framework setup.

---

# Decision 2: H2 Database

## Decision

H2 was selected as the database.

## Rationale

H2 provides:

- zero external setup
- fast startup
- SQL support
- compatibility with JDBC
- simple local execution for reviewers

Using H2 keeps the project self-contained while still satisfying the requirement for database-backed pagination.

---

# Decision 3: Raw SQL with JdbcTemplate

## Decision

Pagination and filtering were implemented using raw SQL through Spring `JdbcTemplate`.

## Rationale

The assignment explicitly prohibited Hibernate and JPA.

Using raw SQL provides:

- full control over pagination query shape
- deterministic ordering
- explicit cursor semantics
- predictable SQL execution

This is especially important for keyset pagination correctness.

---

# Decision 4: Cursor-Based Pagination

## Decision

Cursor pagination uses:

```text
(start_time, id)
