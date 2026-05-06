DROP TABLE IF EXISTS event_tags;
DROP TABLE IF EXISTS events;

CREATE TABLE events (
    id VARCHAR(50) PRIMARY KEY,
    start_time BIGINT NOT NULL,
    end_time BIGINT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description CLOB,
    category VARCHAR(50),
    venue VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    organizer VARCHAR(255),
    price_cents INT,
    is_free BOOLEAN
);

CREATE TABLE event_tags (
    event_id VARCHAR(50) NOT NULL,
    tag VARCHAR(100) NOT NULL,
    FOREIGN KEY (event_id) REFERENCES events(id)
);

CREATE INDEX idx_events_start_time
ON events(start_time, id);

CREATE INDEX idx_events_category
ON events(category);

CREATE INDEX idx_events_city
ON events(city);

CREATE INDEX idx_event_tags_tag
ON event_tags(tag);