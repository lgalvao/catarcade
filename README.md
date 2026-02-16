#  CatArcade

**CatArcade** is a high-performance, interactive catalog for Apple Arcade games. Built with **Vue 3** and powered by a custom **Python data pipeline**, it provides a clean, searchable, and verified database of titles, focusing on device compatibility (especially Apple TV) and local multiplayer support.

---

## 🚀 Key Features

- **🔍 Smart Search**: Instant filtering by title or developer.
- **📺 Apple TV Support**: Verified compatibility via a curated whitelist (`appletv_support.json`).
- **👥 Local Multiplayer**: Detection of couch co-op games through description keywords and manual overrides.
- **🛡️ Strict Arcade Verification**: Automatically filters out F2P games with In-App Purchases (IAPs) and non-Arcade versions.
- **📱 Device Normalization**: Consistent labeling for `iPhone`, `iPad`, `AppleTV`, and `Mac`.
- **🕒 Status Tracking**: Visual distinction between "Active" and "Legacy" (games that left Arcade) titles.
- **🖼️ Rich Metadata**: Icons, screenshots, ratings, and full descriptions fetched directly from the App Store.

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: [Vue 3](https://vuejs.org/) (Composition API + TypeScript)
- **Build Tool**: [Vite](https://vitejs.dev/)
- **Styling**: [Tailwind CSS](https://tailwindcss.com/)
- **State**: Reactive `ref` and `computed` properties for real-time filtering.

### Data Processing (Python)
- **Scraping**: `BeautifulSoup` & `urllib` for Wikipedia parsing.
- **API**: iTunes Search/Lookup API for batch data enrichment.
- **Verification**: Custom logic to ensure data integrity and filter out false positives.

---

## 📁 Project Structure

- `src/`: Vue 3 application source code.
- `src/catalog.json`: The **Source of Truth** for the web application.
- `scripts/`: Python tools for data ingestion and enrichment.
- `data/`: Raw data, manual whitelists, and intermediate processing results.
- `public/`: Static assets.

---

## ⚙️ How to Run

### 1. Web Interface (Frontend)
Requires [Node.js](https://nodejs.org/).

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

### 2. Data Pipeline (Python)
To update the catalog from scratch or refresh screenshots/ratings:

```bash
# 1. Scrape Wikipedia for the base list
python3 scripts/wiki_parser.py

# 2. Search iTunes for missing URLs/IDs
python3 scripts/fetch_itunes.py

# 3. Enrich with metadata (screenshots, icons, ratings)
# This step performs the strict Arcade and IAP checks.
python3 scripts/enrich_catalog.py

# 4. Final merges and link corrections
python3 scripts/merge_catalogs.py
python3 scripts/merge_mackenzie.py
```

---

## 🤖 AI-Ready
This project includes `GEMINI.md` and `AGENTS.md` to provide context and specialized instructions for AI agents (like Gemini CLI, Copilot, etc.) to maintain data integrity and project standards.

---

## 📜 License
This project is for personal use and cataloging purposes. All game assets (icons, screenshots, descriptions) are property of their respective owners and fetched via the iTunes API.
