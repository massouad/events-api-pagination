package com.example.eventsapi.controller;

import com.example.eventsapi.model.Cursor;
import com.example.eventsapi.model.EventDto;
import com.example.eventsapi.model.EventsResponse;
import com.example.eventsapi.repository.EventRepository;
import com.example.eventsapi.service.CursorService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;

/**
 * REST controller for event search and cursor-based pagination.
 */
@RestController
public class EventController {

    private static final int DEFAULT_LIMIT = 50;
    private static final int MAX_LIMIT = 200;

    private final EventRepository eventRepository;
    private final CursorService cursorService;

    private static final Logger logger =
            LoggerFactory.getLogger(EventController.class);

    /**
     * Creates an EventController.
     *
     * @param eventRepository repository for event queries
     * @param cursorService service for cursor encoding and decoding
     */
    public EventController(EventRepository eventRepository, CursorService cursorService) {
        this.eventRepository = eventRepository;
        this.cursorService = cursorService;
    }

    /**
     * Returns events for a date range using cursor-based pagination.
     *
     * @param startTime start time, inclusive
     * @param endTime end time, exclusive
     * @param limit requested page size
     * @param cursorValue cursor from the previous response
     * @param category optional category filter
     * @param city optional city filter
     * @param tags optional comma-separated tag filter
     * @return paginated events response
     */
    @GetMapping("/events")
    public EventsResponse getEvents(
            @RequestParam("start_time") long startTime,
            @RequestParam("end_time") long endTime,
            @RequestParam(value = "limit", required = false) Integer limit,
            @RequestParam(value = "cursor", required = false) String cursorValue,
            @RequestParam(value = "category", required = false) String category,
            @RequestParam(value = "city", required = false) String city,
            @RequestParam(value = "tags", required = false) String tags
    ) {


        int pageSize = limit == null ? DEFAULT_LIMIT : Math.min(limit, MAX_LIMIT);

        logger.info(
                "Fetching events startTime={} endTime={} limit={} category={} city={} tags={}",
                startTime,
                endTime,
                pageSize,
                category,
                city,
                tags
        );
        int queryLimit = pageSize + 1;

        Cursor cursor = null;
        if (cursorValue != null && !cursorValue.trim().isEmpty()) {
            cursor = cursorService.decode(cursorValue);
        }

        List<EventDto> results = eventRepository.findEvents(
                startTime,
                endTime,
                queryLimit,
                cursor,
                category,
                city,
                tags
        );

        String nextCursor = null;

        if (results.size() > pageSize) {
            EventDto lastEventForPage = results.get(pageSize - 1);
            nextCursor = cursorService.encode(
                    new Cursor(lastEventForPage.getStartTime(), lastEventForPage.getId())
            );
            results = results.subList(0, pageSize);
        }

        return new EventsResponse(results, nextCursor);
    }
}