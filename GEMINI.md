# CatArcade Project Guide

## Project Overview
CatArcade is a comprehensive Apple Arcade game catalog web application. It features a modern frontend built with **Vue 3** and a robust data enrichment pipeline powered by **Python**. The project aims to provide an accurate, searchable, and filterable list of Apple Arcade games, with specific focus on identifying Apple TV support and local multiplayer capabilities.

### Tech Stack
- **Frontend**: Vue 3 (Composition API), TypeScript, Vite, Tailwind CSS.
- **Backend/Data**: Python 3 for scraping, fetching from iTunes API, and merging data.
- **Storage**: Flat JSON files (`src/catalog.json`, `data/*.json`).

### Architecture
The project follows a decoupled architecture between data ingestion and display:
1.  **Scripts**: Python scripts in `scripts/` process raw data from Wikipedia and the iTunes API, saving intermediate results in `data/` and the final enriched catalog in `src/catalog.json`.
2.  **Frontend**: A single-page Vue application that consumes `src/catalog.json` as its primary database, providing high-performance filtering and search.

---

## Building and Running

### Frontend (Web Application)
The frontend uses standard NPM scripts for development and production.

```bash
# Install dependencies
npm install

# Start development server (Vite)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Data Pipeline (Python Scripts)
The catalog is updated through a multi-step sequence. Ensure you have Python 3 installed.

1.  **Extract from Wiki**: `python scripts/wiki_parser.py`
    - Scrapes the initial list of games from Wikipedia and saves to `data/catalog.json`.
2.  **Fetch Store Data**: `python scripts/fetch_itunes.py`
    - Searches the iTunes API for missing App Store URLs and IDs.
3.  **Merge Data**: `python scripts/merge_catalogs.py`
    - Combines manual overrides and new findings into a cohesive JSON structure.
4.  **Enrich Catalog**: `python scripts/enrich_catalog.py`
    - Fetches screenshots, icons, descriptions, and ratings.
    - **Critical Logic**: Filters out F2P games with IAPs and detects Apple TV support using a confirmed whitelist (`data/appletv_support.json`).
5.  **Final Polish**: `python scripts/merge_mackenzie.py`
    - Integrates additional deep links and metadata.

---

## Development Conventions

### Data Integrity & Verification
- **Arcade Verification**: A game is considered "Arcade" only if:
    1. Its price is 0 (or null in the API).
    2. It contains NO "in-app purchases" in its advisories.
    3. Its `bundleId` contains `.arcade` or `.applearcade`, or its description explicitly mentions Arcade.
- **Apple TV Support**: Detection is strictly tied to `data/appletv_support.json` to avoid false positives from the general iTunes API.
- **Device Normalization**: Device names are standardized to `iPhone`, `iPad`, `AppleTV`, and `Mac`.

### Frontend Patterns
- **Computed Filters**: All filtering (Status, Apple TV, Multiplayer) is handled via Vue `computed` properties for reactivity.
- **Local Multiplayer Detection**: Uses a combination of title-based manual overrides and keyword scanning in descriptions.
- **Styling**: Uses Tailwind CSS with a mobile-first, cards-based UI approach.

### Key Files
- `src/catalog.json`: The "Source of Truth" for the web application.
- `data/appletv_support.json`: Manually verified whitelist for tvOS compatibility.
- `scripts/enrich_catalog.py`: The most complex script, handling API batch lookups and strict validation logic.
