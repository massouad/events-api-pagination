package com.example.eventsapi.repository;

import com.example.eventsapi.model.Cursor;
import com.example.eventsapi.model.EventDto;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Repository for querying events using raw SQL and JDBC.
 */
@Repository
public class EventRepository {

    private final JdbcTemplate jdbcTemplate;

    /**
     * Creates an EventRepository.
     *
     * @param jdbcTemplate JDBC template
     */
    public EventRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    /**
     * Finds events for a date range with optional filters and cursor pagination.
     *
     * @param startTime start of date range, inclusive
     * @param endTime end of date range, exclusive
     * @param limit max number of events plus one
     * @param cursor decoded cursor, or null
     * @param category optional category filter
     * @param city optional city filter
     * @param tagsCsv optional comma-separated tags
     * @return matching events
     */
    public List<EventDto> findEvents(
            long startTime,
            long endTime,
            int limit,
            Cursor cursor,
            String category,
            String city,
            String tagsCsv
    ) {
        StringBuilder sql = new StringBuilder();
        List<Object> params = new ArrayList<Object>();

        sql.append("SELECT e.* FROM events e ");
        sql.append("WHERE e.start_time >= ? AND e.start_time < ? ");

        params.add(startTime);
        params.add(endTime);

        if (category != null && !category.trim().isEmpty()) {
            sql.append("AND e.category = ? ");
            params.add(category);
        }

        if (city != null && !city.trim().isEmpty()) {
            sql.append("AND e.city = ? ");
            params.add(city);
        }

        if (tagsCsv != null && !tagsCsv.trim().isEmpty()) {
            List<String> tags = Arrays.asList(tagsCsv.split(","));

            sql.append("AND EXISTS (");
            sql.append("SELECT 1 FROM event_tags t ");
            sql.append("WHERE t.event_id = e.id AND t.tag IN (");

            for (int i = 0; i < tags.size(); i++) {
                if (i > 0) {
                    sql.append(", ");
                }
                sql.append("?");
                params.add(tags.get(i).trim());
            }

            sql.append(")) ");
        }

        if (cursor != null) {
            sql.append("AND (e.start_time > ? OR (e.start_time = ? AND e.id > ?)) ");
            params.add(cursor.getStartTime());
            params.add(cursor.getStartTime());
            params.add(cursor.getId());
        }

        sql.append("ORDER BY e.start_time ASC, e.id ASC ");
        sql.append("LIMIT ?");

        params.add(limit);

        List<EventDto> events = jdbcTemplate.query(
                sql.toString(),
                params.toArray(),
                (rs, rowNum) -> {
                    EventDto event = new EventDto();
                    event.setId(rs.getString("id"));
                    event.setStartTime(rs.getLong("start_time"));
                    event.setEndTime(rs.getLong("end_time"));
                    event.setTitle(rs.getString("title"));
                    event.setDescription(rs.getString("description"));
                    event.setCategory(rs.getString("category"));
                    event.setVenue(rs.getString("venue"));
                    event.setCity(rs.getString("city"));
                    event.setState(rs.getString("state"));
                    event.setOrganizer(rs.getString("organizer"));
                    event.setPriceCents(rs.getInt("price_cents"));
                    event.setFree(rs.getBoolean("is_free"));
                    event.setTags(findTagsByEventId(rs.getString("id")));
                    return event;
                }
        );

        return events;
    }

    private List<String> findTagsByEventId(String eventId) {
        return jdbcTemplate.queryForList(
                "SELECT tag FROM event_tags WHERE event_id = ? ORDER BY tag ASC",
                String.class,
                eventId
        );
    }
}