#!/usr/bin/env python3
"""Generate seed_data.jsonl for the Events API pagination challenge.

Produces ~2,000 events across ~180 days with structured JSON payloads.
Uses a fixed random seed for deterministic output.

Usage:
    python3 generate_seed_data.py            # writes seed_data.jsonl
    python3 generate_seed_data.py --count 500 # override event count
"""

import argparse
import json
import random
import sys
from datetime import datetime, timedelta, timezone

SEED = 42
DEFAULT_COUNT = 2000

CATEGORIES = ["music", "tech", "food", "sports", "arts", "comedy", "wellness", "community"]

CITIES = {
    "New York": {
        "state": "NY",
        "venues": [
            "Blue Note", "Madison Square Garden", "Brooklyn Mirage", "Bowery Ballroom",
            "The Beacon Theatre", "Village Vanguard", "Irving Plaza", "Webster Hall",
            "Rockwood Music Hall", "Joe's Pub",
        ],
    },
    "Los Angeles": {
        "state": "CA",
        "venues": [
            "The Troubadour", "Hollywood Bowl", "The Wiltern", "The Roxy Theatre",
            "Crypto.com Arena", "The Echo", "El Rey Theatre", "The Mint",
        ],
    },
    "Chicago": {
        "state": "IL",
        "venues": [
            "Metro Chicago", "The Vic Theatre", "Lincoln Hall", "Thalia Hall",
            "Empty Bottle", "Schubas Tavern", "Park West", "The Hideout",
        ],
    },
    "Austin": {
        "state": "TX",
        "venues": [
            "Stubb's BBQ", "Mohawk", "The Continental Club", "Emo's",
            "ACL Live at The Moody Theater", "Antone's", "The Parish",
        ],
    },
    "Seattle": {
        "state": "WA",
        "venues": [
            "The Crocodile", "Neumos", "The Showbox", "Triple Door",
            "Tractor Tavern", "Chop Suey", "The Neptune Theatre",
        ],
    },
    "Denver": {
        "state": "CO",
        "venues": [
            "Red Rocks Amphitheatre", "The Ogden Theatre", "Bluebird Theater",
            "Cervantes' Masterpiece Ballroom", "Globe Hall", "The Gothic Theatre",
        ],
    },
    "Miami": {
        "state": "FL",
        "venues": [
            "Space Miami", "The Fillmore Miami Beach", "Bayfront Park Amphitheater",
            "The Ground", "Club Space", "Oasis Wynwood",
        ],
    },
    "Portland": {
        "state": "OR",
        "venues": [
            "Doug Fir Lounge", "Mississippi Studios", "Crystal Ballroom",
            "Wonder Ballroom", "Holocene", "Revolution Hall",
        ],
    },
    "Boston": {
        "state": "MA",
        "venues": [
            "Paradise Rock Club", "The Sinclair", "Brighton Music Hall",
            "House of Blues Boston", "The Middle East", "Great Scott",
        ],
    },
    "San Francisco": {
        "state": "CA",
        "venues": [
            "The Fillmore", "Great American Music Hall", "The Independent",
            "Bottom of the Hill", "Slim's", "The Chapel",
        ],
    },
}

TAGS_BY_CATEGORY = {
    "music": ["jazz", "rock", "indie", "electronic", "hip-hop", "classical", "live-music", "dj", "acoustic", "open-mic"],
    "tech": ["ai", "web-dev", "mobile", "data-science", "devops", "startup", "networking", "hackathon", "open-source", "demo-day"],
    "food": ["cooking-class", "wine-tasting", "beer", "vegan", "brunch", "farm-to-table", "street-food", "baking", "cocktails"],
    "sports": ["running", "yoga", "cycling", "basketball", "soccer", "climbing", "hiking", "fitness", "martial-arts"],
    "arts": ["painting", "sculpture", "photography", "film", "theater", "dance", "gallery", "street-art", "crafts"],
    "comedy": ["standup", "improv", "sketch", "open-mic", "roast", "storytelling", "satire"],
    "wellness": ["meditation", "yoga", "breathwork", "sound-bath", "nutrition", "mindfulness", "spa", "retreat"],
    "community": ["volunteer", "book-club", "board-games", "trivia", "cleanup", "fundraiser", "meetup", "potluck"],
}

TITLE_TEMPLATES = {
    "music": [
        "{adj} Jazz Night at {venue}",
        "Live {genre} at {venue}",
        "{genre} Showcase: {venue}",
        "Acoustic Evening at {venue}",
        "{venue} Presents: {adj} Sounds",
        "Open Mic Night at {venue}",
        "DJ {name} at {venue}",
        "{genre} Festival Preview at {venue}",
        "Album Release Party at {venue}",
        "Battle of the Bands at {venue}",
    ],
    "tech": [
        "{city} Tech Meetup: {topic}",
        "Hackathon: {topic}",
        "{topic} Workshop at {venue}",
        "Demo Day: {adj} Startups",
        "{topic} Conference at {venue}",
        "Lightning Talks: {topic}",
        "Code & Coffee: {topic}",
        "Panel: The Future of {topic}",
    ],
    "food": [
        "{adj} Cooking Class at {venue}",
        "Wine Tasting: {region} Selections",
        "Farm-to-Table Dinner at {venue}",
        "{adj} Brunch at {venue}",
        "Beer Pairing Night at {venue}",
        "Street Food Festival at {venue}",
        "Cocktail Masterclass at {venue}",
        "Baking Workshop: {item}",
    ],
    "sports": [
        "Morning Run Club - {location}",
        "Yoga in the Park - {location}",
        "{adj} Cycling Tour",
        "Pickup Basketball at {venue}",
        "Rock Climbing Session at {venue}",
        "Group Hike: {trail}",
        "Fitness Bootcamp at {venue}",
        "{adj} 5K Race",
    ],
    "arts": [
        "Gallery Opening: {artist}",
        "Photography Walk - {location}",
        "Film Screening: {film}",
        "Theater Night: {play}",
        "Painting Workshop at {venue}",
        "{adj} Art Market at {venue}",
        "Dance Performance at {venue}",
        "Street Art Tour - {location}",
    ],
    "comedy": [
        "Stand-Up Night at {venue}",
        "Improv Show at {venue}",
        "Comedy Open Mic at {venue}",
        "{name} Live at {venue}",
        "Sketch Comedy Showcase at {venue}",
        "Roast Battle at {venue}",
        "Storytelling Night at {venue}",
    ],
    "wellness": [
        "Morning Meditation at {venue}",
        "Sound Bath at {venue}",
        "Breathwork Session at {venue}",
        "{adj} Yoga Retreat",
        "Mindfulness Workshop at {venue}",
        "Wellness Day at {venue}",
        "Nutrition Talk at {venue}",
    ],
    "community": [
        "Volunteer: {cause}",
        "Book Club: {genre} Month",
        "Board Game Night at {venue}",
        "Trivia Night at {venue}",
        "Park Cleanup - {location}",
        "Neighborhood Potluck at {venue}",
        "Fundraiser for {cause}",
        "Community Meetup at {venue}",
    ],
}

ADJECTIVES = ["Chill", "Electric", "Vibrant", "Late-Night", "Sunday", "Saturday", "Downtown",
              "Rooftop", "Underground", "Outdoor", "Monthly", "Weekly", "Annual", "Pop-Up"]

GENRES = ["Jazz", "Rock", "Indie", "Electronic", "Hip-Hop", "Classical", "Folk", "Blues", "R&B", "Punk"]
TECH_TOPICS = ["AI/ML", "Web Development", "Cloud Native", "Data Engineering", "Mobile Apps",
               "DevOps", "Cybersecurity", "Blockchain", "API Design", "System Design"]
WINE_REGIONS = ["Napa Valley", "Bordeaux", "Tuscany", "Willamette Valley", "Rioja", "Barossa Valley"]
BAKING_ITEMS = ["Sourdough Bread", "French Pastries", "Artisan Pizza", "Holiday Cookies", "Croissants"]
TRAILS = ["Bear Mountain", "Runyon Canyon", "Lakefront Trail", "Forest Park", "Camelback Mountain"]
ARTISTS = ["Modern Abstracts", "Local Emerging Artists", "Photography Collective", "Digital Art", "Mixed Media"]
FILMS = ["Classic Sci-Fi", "Indie Shorts", "Documentary Series", "Foreign Cinema", "Cult Classics"]
PLAYS = ["One-Act Festival", "Shakespeare Remix", "New Works Showcase", "Improv Musical", "Monologue Night"]
DJ_NAMES = ["Nova", "Pulse", "Echo", "Drift", "Flux", "Vibe", "Haze", "Prism", "Orbit", "Lux"]
CAUSES = ["Local Schools", "Community Garden", "Animal Shelter", "Food Bank", "Youth Programs", "Park Restoration"]
BOOK_GENRES = ["Sci-Fi", "Mystery", "Non-Fiction", "Fantasy", "Biography", "Poetry"]

ORGANIZERS_BY_CATEGORY = {
    "music": ["{venue} Productions", "{city} Music Collective", "Live Nation Local", "Indie Presents",
              "{venue} Events", "SoundWave Productions"],
    "tech": ["{city} Tech Community", "DevHub {city}", "Startup Grind {city}", "Code & Co.",
             "TechTalks {city}", "Hack Collective"],
    "food": ["{city} Foodies", "Taste of {city}", "Culinary Adventures", "Fork & Glass",
             "{venue} Kitchen", "Local Flavor Co."],
    "sports": ["{city} Athletics Club", "FitLife {city}", "Urban Runners {city}", "Peak Performance",
               "Active {city}", "Trail Blazers {city}"],
    "arts": ["{city} Arts Council", "Creative Collective", "Gallery Network {city}", "ArtSpace {city}",
             "{venue} Gallery", "Indie Arts Co."],
    "comedy": ["Laugh Factory {city}", "Comedy Underground", "{venue} Comedy", "HaHa Productions",
               "Late Night Laughs", "Giggle Box"],
    "wellness": ["Zen {city}", "Mindful Living Co.", "Wellness Collective", "Balance Studio {city}",
                 "Inner Peace {city}", "Breathe {city}"],
    "community": ["{city} Community Board", "Neighbors United", "Local Good {city}", "Together {city}",
                  "Community First", "{city} Volunteers"],
}

DESCRIPTION_TEMPLATES = {
    "music": [
        "Join us for an unforgettable night of live {genre} at {venue}. Doors open at {door_time}.",
        "Experience the best {genre} {city} has to offer. Featured performers from the local scene and beyond.",
        "{venue} hosts a special evening of {genre} music. Full bar and light bites available.",
        "An intimate {genre} performance in the heart of {city}. Limited seating, arrive early.",
    ],
    "tech": [
        "Connect with fellow developers and tech enthusiasts. This month's focus: {topic}.",
        "Hands-on workshop covering {topic}. Bring your laptop and come ready to build.",
        "Hear from industry experts on {topic}. Networking and refreshments follow the talks.",
        "A deep dive into {topic} with live demos and Q&A. All experience levels welcome.",
    ],
    "food": [
        "A curated culinary experience at {venue}. Learn techniques from professional chefs.",
        "Explore flavors from around the world in this hands-on session. All ingredients provided.",
        "Indulge in a multi-course experience at {venue}. Reservations recommended.",
        "Discover new tastes and meet fellow food lovers in {city}.",
    ],
    "sports": [
        "Get moving with this group session in {city}. All fitness levels welcome.",
        "Join the community for an energizing workout. Equipment and water provided.",
        "A fun, social way to stay active. Meet at {venue} and bring comfortable shoes.",
        "Challenge yourself and connect with the local fitness community.",
    ],
    "arts": [
        "Explore creativity at {venue}. Materials provided, no experience necessary.",
        "A showcase of local talent in {city}. Opening night reception with refreshments.",
        "Immerse yourself in art and culture at this special event. Free admission.",
        "Guided tour and hands-on experience at {venue}. Perfect for all ages.",
    ],
    "comedy": [
        "Laugh the night away at {venue}. Featuring top local and touring comedians.",
        "An evening of non-stop laughs in {city}. Two-drink minimum, full menu available.",
        "The best comedy night in town. New performers every week at {venue}.",
        "Come for the laughs, stay for the vibes. Doors open 30 minutes before showtime.",
    ],
    "wellness": [
        "Find your center with this guided session at {venue}. Mats and props provided.",
        "A restorative experience designed to help you unwind. All levels welcome.",
        "Reconnect with yourself in a peaceful setting in {city}. Wear comfortable clothing.",
        "Expert-led wellness session focusing on balance and mindfulness.",
    ],
    "community": [
        "Come together with your neighbors for a fun and meaningful event in {city}.",
        "Give back to the community while meeting new people. No experience required.",
        "A welcoming gathering at {venue}. Refreshments and good company guaranteed.",
        "Build connections and make a difference in {city}. Everyone is welcome.",
    ],
}


def generate_title(category, venue, city, rng):
    template = rng.choice(TITLE_TEMPLATES[category])
    return template.format(
        adj=rng.choice(ADJECTIVES),
        venue=venue,
        city=city,
        genre=rng.choice(GENRES),
        topic=rng.choice(TECH_TOPICS),
        region=rng.choice(WINE_REGIONS),
        item=rng.choice(BAKING_ITEMS),
        location=f"{city} {rng.choice(['Park', 'Waterfront', 'Downtown', 'Midtown'])}",
        trail=rng.choice(TRAILS),
        artist=rng.choice(ARTISTS),
        film=rng.choice(FILMS),
        play=rng.choice(PLAYS),
        name=rng.choice(DJ_NAMES),
        cause=rng.choice(CAUSES),
        genre_book=rng.choice(BOOK_GENRES),
    )


def generate_description(category, venue, city, rng):
    template = rng.choice(DESCRIPTION_TEMPLATES[category])
    hour = rng.choice([6, 7, 8])
    door_time = f"{hour}:00 PM"
    return template.format(
        venue=venue,
        city=city,
        genre=rng.choice(GENRES),
        topic=rng.choice(TECH_TOPICS),
        door_time=door_time,
    )


def generate_organizer(category, venue, city, rng):
    template = rng.choice(ORGANIZERS_BY_CATEGORY[category])
    return template.format(venue=venue, city=city)


def generate_events(count, rng):
    start_date = datetime(2024, 2, 1, tzinfo=timezone.utc)
    span_days = 180
    city_names = list(CITIES.keys())
    events = []

    # Pre-generate a set of timestamps with clustering.
    # Some timestamps are reused many times to stress tie-breaking.
    base_timestamps = []
    d = start_date
    while d < start_date + timedelta(days=span_days):
        num_slots = rng.randint(1, 4)
        for _ in range(num_slots):
            hour = rng.choice([9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21])
            ts = int(d.replace(hour=hour, minute=0, second=0).timestamp())
            base_timestamps.append(ts)
        d += timedelta(days=1)

    for i in range(count):
        event_id = f"evt-{i+1:04d}"
        ts = rng.choice(base_timestamps)
        duration_hours = rng.randint(1, 6)
        end_ts = ts + duration_hours * 3600

        category = rng.choice(CATEGORIES)
        city_name = rng.choice(city_names)
        city_info = CITIES[city_name]
        venue = rng.choice(city_info["venues"])

        category_tags = TAGS_BY_CATEGORY[category]
        num_tags = rng.randint(2, min(4, len(category_tags)))
        tags = rng.sample(category_tags, num_tags)

        price = 0 if rng.random() < 0.15 else rng.randint(5, 250) * 100

        event = {
            "id": event_id,
            "start_time": ts,
            "end_time": end_ts,
            "title": generate_title(category, venue, city_name, rng),
            "description": generate_description(category, venue, city_name, rng),
            "category": category,
            "location": {
                "venue": venue,
                "city": city_name,
                "state": city_info["state"],
            },
            "organizer": generate_organizer(category, venue, city_name, rng),
            "price_cents": price,
            "is_free": price == 0,
            "tags": sorted(tags),
        }
        events.append(event)

    return events


def main():
    parser = argparse.ArgumentParser(description="Generate seed_data.jsonl")
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT, help="Number of events to generate")
    parser.add_argument("--output", type=str, default="seed_data.jsonl", help="Output file path")
    args = parser.parse_args()

    rng = random.Random(SEED)
    events = generate_events(args.count, rng)

    with open(args.output, "w") as f:
        for event in events:
            f.write(json.dumps(event, separators=(",", ":")) + "\n")

    # Print summary stats
    categories = {}
    cities = {}
    timestamps = {}
    free_count = 0
    for e in events:
        categories[e["category"]] = categories.get(e["category"], 0) + 1
        cities[e["location"]["city"]] = cities.get(e["location"]["city"], 0) + 1
        timestamps[e["start_time"]] = timestamps.get(e["start_time"], 0) + 1
        if e["is_free"]:
            free_count += 1

    max_ts_count = max(timestamps.values())
    ts_with_many = sum(1 for c in timestamps.values() if c >= 10)

    print(f"Generated {len(events)} events -> {args.output}")
    print(f"  Categories: {dict(sorted(categories.items()))}")
    print(f"  Cities: {dict(sorted(cities.items()))}")
    print(f"  Free events: {free_count} ({100*free_count/len(events):.1f}%)")
    print(f"  Distinct timestamps: {len(timestamps)}")
    print(f"  Max events sharing one timestamp: {max_ts_count}")
    print(f"  Timestamps with 10+ events: {ts_with_many}")


if __name__ == "__main__":
    main()
