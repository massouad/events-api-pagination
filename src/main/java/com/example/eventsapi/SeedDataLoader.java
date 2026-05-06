package com.example.eventsapi;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.boot.CommandLineRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;

/**
 * Loads seed event data into the database on application startup.
 */
@Component
public class SeedDataLoader implements CommandLineRunner {

    private final JdbcTemplate jdbcTemplate;
    private final ObjectMapper objectMapper;

    /**
     * Creates a new SeedDataLoader.
     *
     * @param jdbcTemplate JDBC template for database access
     * @param objectMapper JSON parser
     */
    public SeedDataLoader(JdbcTemplate jdbcTemplate, ObjectMapper objectMapper) {
        this.jdbcTemplate = jdbcTemplate;
        this.objectMapper = objectMapper;
    }

    /**
     * Loads seed data from seed_data.jsonl into the database.
     *
     * @param args startup arguments
     * @throws Exception if loading fails
     */
    @Override
    public void run(String... args) throws Exception {

        Integer count = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM events",
                Integer.class
        );

        if (count != null && count > 0) {
            return;
        }

        InputStream inputStream = getClass()
                .getClassLoader()
                .getResourceAsStream("seed_data.jsonl");

        if (inputStream == null) {
            throw new RuntimeException("seed_data.jsonl not found");
        }

        BufferedReader reader = new BufferedReader(
                new InputStreamReader(inputStream)
        );

        String line;

        while ((line = reader.readLine()) != null) {

            JsonNode event = objectMapper.readTree(line);

            jdbcTemplate.update(
                    "INSERT INTO events " +
                            "(id, start_time, end_time, title, description, category, venue, city, state, organizer, price_cents, is_free) " +
                            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",

                    event.get("id").asText(),
                    event.get("start_time").asLong(),
                    event.get("end_time").asLong(),
                    event.get("title").asText(),
                    event.get("description").asText(),
                    event.get("category").asText(),
                    event.get("location").get("venue").asText(),
                    event.get("location").get("city").asText(),
                    event.get("location").get("state").asText(),
                    event.get("organizer").asText(),
                    event.get("price_cents").asInt(),
                    event.get("is_free").asBoolean()
            );

            for (JsonNode tag : event.get("tags")) {
                jdbcTemplate.update(
                        "INSERT INTO event_tags (event_id, tag) VALUES (?, ?)",
                        event.get("id").asText(),
                        tag.asText()
                );
            }
        }

        System.out.println("Seed data loaded successfully.");
    }
}
