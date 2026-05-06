package com.example.eventsapi.model;

/**
 * Represents the pagination cursor position.
 * The cursor points to the last event returned on the previous page.
 */
public class Cursor {

    private long startTime;
    private String id;

    /**
     * Creates an empty cursor.
     */
    public Cursor() {
    }

    /**
     * Creates a cursor for a specific event position.
     *
     * @param startTime event start time
     * @param id event id
     */
    public Cursor(long startTime, String id) {
        this.startTime = startTime;
        this.id = id;
    }

    public long getStartTime() {
        return startTime;
    }

    public void setStartTime(long startTime) {
        this.startTime = startTime;
    }

    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }
}