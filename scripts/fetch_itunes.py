import json
import urllib.request
import urllib.parse
import time

def fetch_arcade_games():
    base_url = "https://itunes.apple.com/search"
    # Searching for "Apple Arcade" seems to return many of them
    params = {
        "term": "Apple Arcade",
        "entity": "software",
        "limit": 200,
        "country": "us"
    }
    
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    print(f"Fetching: {url}")
    
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
    
    results = data.get('results', [])
    
    arcade_games = []
    for r in results:
        # Basic checks
        price = r.get("price")
        formatted_price = r.get("formattedPrice", "")
        description = r.get("description", "").lower()
        bundle_id = r.get("bundleId", "").lower()
        advisories = [a.lower() for a in r.get("advisories", [])]
        
        # 1. Price must be 0 or None (Arcade games don't have a purchase price)
        if price is not None and price > 0:
            continue
            
        # 2. Must NOT have In-App Purchases (Very common in Free games like Shooty Skies)
        if any("in-app purchases" in a for a in advisories):
            continue
            
        # 3. Validation by description or bundleId
        is_arcade = (
            "apple arcade" in description or 
            ".arcade" in bundle_id or 
            ".applearcade" in bundle_id or
            # Arcade games often don't have "Free" as formatted price in some API views, 
            # but they always lack IAP.
            (price is None and formatted_price == "") 
        )
        
        if is_arcade:
            arcade_games.append({
                "title": r.get("trackName"),
                "developer": r.get("artistName"),
                "releaseDate": r.get("releaseDate"),
                "genres": r.get("genres"),
                "description": r.get("description", "")[:200] + "...",
                "bundleId": bundle_id,
                "url": r.get("trackViewUrl")
            })
    
    return arcade_games

if __name__ == "__main__":
    games = fetch_arcade_games()
    with open('data/itunes_arcade.json', 'w') as f:
        json.dump(games, f, indent=2)
    print(f"Found {len(games)} arcade games via iTunes API")
