# AI Agent Instructions for CatArcade

This document provides specialized context and operational rules for AI agents (like Gemini, Copilot, etc.) interacting with the CatArcade codebase.

## Core Mandates & Logic

### 1. Arcade Game Verification (The "Strict" Rule)
When adding or updating games, you **MUST** ensure they are genuine Apple Arcade titles.
- **NEVER** include games with "In-App Purchases" (IAPs). Check the `advisories` field in iTunes API results.
- **VERIFY** the `bundleId` contains `.arcade` or `.applearcade`.
- **STATUS**: If a game is found on the App Store but fails the Arcade check (e.g., it's now a "Greats" + version with IAPs or a standalone paid app), mark it as `status: "Left Arcade"`.

### 2. Apple TV Support
- **SOURCE OF TRUTH**: `data/appletv_support.json` is the definitive whitelist for tvOS support.
- **LOGIC**: Do not trust the general `supportedDevices` list from the iTunes API for Apple TV unless the game is explicitly in the whitelist or confirmed via the `tvSoftware` entity.
- **CONVENTION**: Normalize the string to exactly `AppleTV` (no spaces).

### 3. Device Name Normalization
Always use these exact strings for the `devices` array:
- `iPhone`
- `iPad`
- `AppleTV`
- `Mac`

## Common Tasks & Workflows

### Updating the Catalog
If asked to "update data" or "refresh the catalog", follow this exact sequence:
1. `python3 scripts/wiki_parser.py` (Base list)
2. `cp data/catalog.json src/catalog.json` (Initialize src)
3. `python3 scripts/enrich_catalog.py` (Fetch icons, screenshots, and perform strict filtering)

### Adding a Manual Override
- For local multiplayer keywords or specific game metadata that the API misses, look at `src/App.vue` (for UI-level overrides) or `scripts/merge_catalogs.py` (for data-level overrides).

### UI Modifications
- **FRAMEWORK**: Vue 3 with `<script setup lang="ts">`.
- **STYLING**: Tailwind CSS utility classes only. Avoid custom CSS in `style.css` unless absolutely necessary.
- **REALTIVITY**: Use `computed` for all filtering logic in `App.vue`.

## Data Schema Reference
Each entry in `src/catalog.json` should ideally follow this structure:
```json
{
  "title": "Game Name",
  "developer": "Dev Name",
  "publisher": "Pub Name",
  "url": "App Store URL",
  "icon": "URL to 100x100 artwork",
  "description": "Full game description",
  "screenshots": ["url1", "url2", "url3"],
  "devices": ["iPhone", "iPad", "AppleTV", "Mac"],
  "rating": 4.5,
  "status": "Active",
  "genres": ["Action", "Platformer"]
}
```

## Safety & Performance
- **iTunes API**: When running `enrich_catalog.py`, it uses batch lookups (50 IDs at a time) to avoid rate limiting. Do not revert to single-request lookups.
- **Skipping**: The scripts are optimized to skip games marked as `Left Arcade`. Do not remove this optimization.
