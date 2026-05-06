Mark Assouad Solution:

# Events API

Spring Boot backend API for querying events by date range using cursor-based pagination.

## Requirements

- Java 17+
- Maven 3.9+

## Run the application

```bash
mvn spring-boot:run


The API runs at:
http://localhost:8080

Run tests
mvn test


Database

This project usesan in-memory H2 database

Schema is defined in:

src/main/resources/schema.sql

Seed data is loaded from:

src/main/resources/seed_data.jsonl

Data is loaded automatically on application startup.

Endpoint
GET /events

Returns events for a date range with optional filters and cursor-based pagination.

Request parameters
Parameter	Required	Description
start_time	yes	Inclusive Unix timestamp start
end_time	yes	Exclusive Unix timestamp end
limit	no	Page size. Defaults to 50, max 200
cursor	no	Cursor from previous response
category	no	Exact category match
city	no	Exact city match
tags	no	Comma-separated tags. Matches any tag
Example requests

First page:

curl "http://localhost:8080/events?start_time=0&end_time=9999999999&limit=5"

Next page:

curl "http://localhost:8080/events?start_time=0&end_time=9999999999&limit=5&cursor=PASTE_CURSOR_HERE"

Category filter:
curl "http://localhost:8080/events?start_time=0&end_time=9999999999&category=music&limit=5"

City filter:
curl "http://localhost:8080/events?start_time=0&end_time=9999999999&city=New%20York&limit=5"

Tags filter:
curl "http://localhost:8080/events?start_time=0&end_time=9999999999&tags=jazz,nightlife&limit=5"

Response shape
{
  "events": [
    {
      "id": "evt-0177",
      "startTime": 1706778000,
      "endTime": 1706799600,
      "title": "Wellness Day at Metro Chicago",
      "description": "Find your center with this guided session at Metro Chicago.",
      "category": "wellness",
      "venue": "Metro Chicago",
      "city": "Chicago",
      "state": "IL",
      "organizer": "Zen Chicago",
      "priceCents": 2100,
      "tags": ["mindfulness", "nutrition", "spa", "yoga"],
      "free": false
    }
  ],
  "nextCursor": "opaque-cursor-value"
}

nextCursor is null when there are no more pages.

Cursor behavior

Results are ordered by:

start_time ASC, id ASC

The cursor represents the last event returned on the previous page.

When a cursor is provided, the next request starts after that event:

start_time > cursor.start_time
OR (start_time = cursor.start_time AND id > cursor.id)

This prevents duplicate or missing events, even when many events have the same start_time.

The cursor is an opaque Base64-encoded JSON value. Clients should not parse it.

Filter behavior

Filters are applied before pagination.

For example:

/events?start_time=0&end_time=9999999999&category=music&limit=25

returns the first page of only music events.

When requesting the next page, clients must send the same filters with the cursor.

Tests

The integration tests verify:

pagination returns no duplicate event IDs
total paginated results match the database count
pagination works with category filter
pagination works with city filter
pagination works with tag filter
Project Structure

src/main/java/com/example/eventsapi
├── controller
├── model
├── repository
├── service
└── EventsApiApplication.java

Design Decisions
Spring Boot used for REST API implementation
H2 used as an embedded relational database
JDBC + raw SQL used instead of JPA/Hibernate
Cursor-based pagination implemented using:
start_time
id
Tags normalized into a separate event_tags table
Stable ordering guarantees no duplicate or missing events
Pagination Semantics

Pagination is implemented using "start after this position" semantics.

The cursor stores:

{
  "startTime": 1706778000,
  "id": "evt-0703"
}

Encoded as Base64 before returning to the client.

Deliverables Checklist
 Working API — One HTTP endpoint: events for a date range with cursor-based pagination, category, city, and tags filters, and correct cursor logic (callable via REST client).
 Database — H2 relational database with normalized event and tag schema. Data ingested from seed_data.jsonl.
 Tests — Integration tests proving:
no duplicate events across pages
total paginated results match database totals
pagination correctness with category, city, and tags filters
 API contract — README documents request parameters, response shape, cursor usage, ordering semantics, and filtering behavior.
 Javadoc — Public classes and public methods include Javadoc comments.
 Setup/run instructions — README includes instructions for:
installing dependencies
running the application
loading seed data
running tests
Notes
The API uses inclusive start_time
The API uses exclusive end_time
Maximum page size is capped at 200
Seed data loads automatically at startup
