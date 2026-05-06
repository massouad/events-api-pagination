package com.example.eventsapi.service;

import com.example.eventsapi.model.Cursor;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.util.Base64;

/**
 * Encodes and decodes opaque pagination cursors.
 */
@Service
public class CursorService {

    private final ObjectMapper objectMapper;

    /**
     * Creates a new CursorService.
     *
     * @param objectMapper JSON mapper
     */
    public CursorService(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    /**
     * Encodes a cursor as a Base64 JSON string.
     *
     * @param cursor cursor to encode
     * @return opaque cursor string
     */
    public String encode(Cursor cursor) {
        try {
            String json = objectMapper.writeValueAsString(cursor);
            return Base64.getUrlEncoder()
                    .withoutPadding()
                    .encodeToString(json.getBytes(StandardCharsets.UTF_8));
        } catch (Exception e) {
            throw new IllegalArgumentException("Unable to encode cursor", e);
        }
    }

    /**
     * Decodes a Base64 JSON cursor string.
     *
     * @param cursorValue opaque cursor string
     * @return decoded cursor
     */
    public Cursor decode(String cursorValue) {
        try {
            byte[] decoded = Base64.getUrlDecoder().decode(cursorValue);
            String json = new String(decoded, StandardCharsets.UTF_8);
            return objectMapper.readValue(json, Cursor.class);
        } catch (Exception e) {
            throw new IllegalArgumentException("Invalid cursor");
        }
    }
}
