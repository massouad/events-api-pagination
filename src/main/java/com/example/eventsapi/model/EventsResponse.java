package com.example.eventsapi.model;

import java.util.List;

/**
 * Response object for paginated events API results.
 */
public class EventsResponse {

    private List<EventDto> events;
    private String nextCursor;

    /**
     * Creates an empty response.
     */
    public EventsResponse() {
    }

    /**
     * Creates a paginated response.
     *
     * @param events events returned in the current page
     * @param nextCursor cursor for the next page
     */
    public EventsResponse(List<EventDto> events, String nextCursor) {
        this.events = events;
        this.nextCursor = nextCursor;
    }

    public List<EventDto> getEvents() {
        return events;
    }

    public void setEvents(List<EventDto> events) {
        this.events = events;
    }

    public String getNextCursor() {
        return nextCursor;
    }

    public void setNextCursor(String nextCursor) {
        this.nextCursor = nextCursor;
    }
}