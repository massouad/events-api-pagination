package com.example.eventsapi;

import com.example.eventsapi.model.EventsResponse;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.web.server.LocalServerPort;
import org.springframework.boot.test.web.client.TestRestTemplate;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;

import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Integration tests for cursor-based pagination.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
public class EventPaginationIntegrationTest {

    @LocalServerPort
    private int port;

    private final TestRestTemplate restTemplate = new TestRestTemplate();

    @Autowired
    private JdbcTemplate jdbcTemplate;

    /**
     * Verifies that pagination returns no duplicate event IDs without filters.
     */
    @Test
    void noDuplicateEventsAcrossPages() {
        assertPaginationHasNoDuplicates("");
    }

    /**
     * Verifies that pagination returns no duplicate event IDs with category filtering.
     */
    @Test
    void noDuplicatesWithCategoryFilter() {
        assertPaginationHasNoDuplicates("&category=music");
    }

    /**
     * Verifies that pagination returns no duplicate event IDs with city filtering.
     */
    @Test
    void noDuplicatesWithCityFilter() {
        assertPaginationHasNoDuplicates("&city=New%20York");
    }

    /**
     * Verifies that pagination returns no duplicate event IDs with tag filtering.
     */
    @Test
    void noDuplicatesWithTagsFilter() {
        assertPaginationHasNoDuplicates("&tags=jazz,nightlife");
    }

    private void assertPaginationHasNoDuplicates(String extraParams) {
        Set<String> ids = new HashSet<String>();

        String cursor = null;
        int total = 0;

        do {
            String url =
                    "http://localhost:" + port +
                            "/events?start_time=0&end_time=9999999999&limit=25" +
                            extraParams;

            if (cursor != null) {
                url += "&cursor=" + cursor;
            }

            EventsResponse response =
                    restTemplate.getForObject(url, EventsResponse.class);

            assertNotNull(response);
            assertNotNull(response.getEvents());

            response.getEvents().forEach(event -> {
                assertFalse(ids.contains(event.getId()),
                        "Duplicate event id found: " + event.getId());
                ids.add(event.getId());
            });

            total += response.getEvents().size();
            cursor = response.getNextCursor();

        } while (cursor != null);

        assertEquals(ids.size(), total);
    }

    @Test
    void totalCountMatchesAcrossPagination() {

        int expectedTotal = fetchDatabaseCount("");

        Set<String> ids = new HashSet<String>();
        String cursor = null;

        do {
            String url =
                    "http://localhost:" + port +
                            "/events?start_time=0&end_time=9999999999&limit=25";

            if (cursor != null) {
                url += "&cursor=" + cursor;
            }

            EventsResponse response =
                    restTemplate.getForObject(url, EventsResponse.class);

            assertNotNull(response);

            response.getEvents().forEach(event ->
                    ids.add(event.getId())
            );

            cursor = response.getNextCursor();

        } while (cursor != null);

        assertEquals(expectedTotal, ids.size());
    }

    private int fetchDatabaseCount(String extraWhereClause) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM events " + extraWhereClause,
                Integer.class
        );

        assertNotNull(count);
        return count;
    }
}