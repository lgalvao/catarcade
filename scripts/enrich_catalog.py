import json
import urllib.request
import urllib.parse
import time
import re
import random

USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
]

def get_id_from_url(url):
    if not url: return None
    match = re.search(r'id(\d+)', url)
    return match.group(1) if match else None

def fetch_batch_lookup(ids):
    if not ids: return []
    url = f"https://itunes.apple.com/lookup?id={','.join(ids)}&country=us&entity=software,tvSoftware"
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            return data.get('results', [])
    except Exception as e:
        print(f"Batch lookup error: {e}")
        return []

def enrich():
    file_path = 'src/catalog.json'
    with open(file_path, 'r') as f:
        games = json.load(f)

    # Load Apple TV support list
    atv_support_path = 'data/appletv_support.json'
    atv_confirmed = []
    try:
        with open(atv_support_path, 'r') as f:
            atv_confirmed = [name.lower() for name in json.load(f)]
    except FileNotFoundError:
        print("Warning: data/appletv_support.json not found.")

    # 1. First, find games that have a URL but are missing extended info
    # Skip games already marked as 'Left Arcade'
    to_lookup = []
    for g in games:
        if g.get('url') and g.get('status') != 'Left Arcade' and (not g.get('screenshots') or not g.get('description')):
            game_id = get_id_from_url(g['url'])
            if game_id:
                to_lookup.append((game_id, g))

    if to_lookup:
        print(f"Found {len(to_lookup)} games for batch lookup...")
        for i in range(0, len(to_lookup), 50):
            batch = to_lookup[i:i+50]
            batch_ids = [b[0] for b in batch]
            results = fetch_batch_lookup(batch_ids)
            
            # Map results back
            res_map = {str(r['trackId']): r for r in results}
            for game_id, game in batch:
                res = res_map.get(game_id)
                if res:
                    # Validate if it's still a real Arcade game
                    res_description = res.get('description', '').lower()
                    res_bundle_id = res.get('bundleId', '').lower()
                    res_advisories = [a.lower() for a in res.get("advisories", [])]
                    res_price = res.get("price")
                    
                    has_no_iap = not any("in-app purchases" in a for a in res_advisories)
                    is_arcade_explicit = "arcade" in res_description or ".arcade" in res_bundle_id or ".applearcade" in res_bundle_id
                    
                    if not (has_no_iap and (is_arcade_explicit or res_price is None)):
                        print(f"  ID {game_id} ({game['title']}) is no longer Arcade (IAP found or indicators missing). Marking as Left Arcade.")
                        game['status'] = 'Left Arcade'
                        continue

                    game['icon'] = res.get('artworkUrl100')
                    game['description'] = res.get('description', '')
                    game['screenshots'] = res.get('screenshotUrls', [])[:3]
                    game['rating'] = res.get('averageUserRating', 'N/A')
                    
                    # Improved Apple TV support detection
                    api_devices = res.get('supportedDevices', [])
                    
                    # Normalize API device names
                    normalized_devices = set()
                    for d in api_devices:
                        if 'iPhone' in d: normalized_devices.add('iPhone')
                        elif 'iPad' in d: normalized_devices.add('iPad')
                        elif 'AppleTV' in d: normalized_devices.add('AppleTV')
                        elif 'Mac' in d: normalized_devices.add('Mac')
                    
                    # Merge with existing devices (from wiki_parser) if API returns empty
                    devices = list(normalized_devices) if normalized_devices else game.get('devices', [])
                    
                    is_plus_game = game['title'].endswith('+')
                    has_tv_screenshots = bool(res.get('appletvScreenshotUrls') or res.get('screenshotUrlsForTv'))
                    has_tv_device = 'AppleTV' in devices
                    is_atv_confirmed = game['title'].lower() in atv_confirmed
                    
                    # Requirement: All Apple Arcade original games (non-plus) must support Apple TV
                    # App Store Greats (+) games are iOS/iPadOS only, unless explicitly stated or confirmed
                    if has_tv_screenshots or has_tv_device or is_atv_confirmed or not is_plus_game:
                         if 'AppleTV' not in devices:
                             devices.append('AppleTV')
                    
                    game['devices'] = sorted(list(set(devices)))
                    game['ageRating'] = res.get('contentAdvisoryRating', 'N/A')
                    game['status'] = 'Active'
                    size_bytes = int(res.get('fileSizeInBytes', 0))
                    game['size'] = f"{size_bytes / (1024*1024*1024):.2f} GB" if size_bytes > 1024*1024*1024 else f"{size_bytes / (1024*1024):.0f} MB"
                else:
                    # If batch lookup failed for this ID, it likely left Arcade or URL changed
                    print(f"  ID {game_id} no longer found for {game['title']}. Marking as Left Arcade.")
                    # Keep existing data but mark status
                    game['status'] = 'Left Arcade'
            
            print(f"Processed batch {i//50 + 1}...")
            with open(file_path, 'w') as f:
                json.dump(games, f, indent=2)
            time.sleep(1)

    # 2. Now handle games that are totally missing URLs/Icons (Search API)
    # Skip games that are already marked as 'Left Arcade' to save time and API quota
    missing = [g for g in games if not g.get('icon') and g.get('status') != 'Left Arcade']
    if missing:
        print(f"Searching for {len(missing)} missing games...")
        for i, game in enumerate(missing):
            # If we were recently blocked, we should skip or wait
            title = game['title']
            query = f"{title} Arcade"
            url = f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&entity=software&limit=1&country=us"
            
            headers = {"User-Agent": random.choice(USER_AGENTS)}
            req = urllib.request.Request(url, headers=headers)
            
            try:
                with urllib.request.urlopen(req) as response:
                    data = json.loads(response.read().decode())
                    results = data.get('results', [])
                    
                    # Filter results to find a better match
                    best_match = None
                    for res in results:
                        res_title = res.get('trackName', '').lower()
                        res_description = res.get('description', '').lower()
                        res_bundle_id = res.get('bundleId', '').lower()
                        res_advisories = [a.lower() for a in res.get("advisories", [])]
                        res_price = res.get("price")
                        
                        # Criteria for a real Arcade game:
                        # 1. Title match
                        # 2. No In-App Purchases advisory
                        # 3. Explicit indicators (description or bundleId)
                        
                        has_title_match = title.lower() in res_title
                        has_no_iap = not any("in-app purchases" in a for a in res_advisories)
                        is_arcade_explicit = "arcade" in res_description or ".arcade" in res_bundle_id or ".applearcade" in res_bundle_id
                        
                        if has_title_match and has_no_iap and (is_arcade_explicit or res_price is None):
                            best_match = res
                            break
                    
                    if best_match:
                        res = best_match
                        game['icon'] = res.get('artworkUrl100')
                        game['url'] = res.get('trackViewUrl')
                        game['description'] = res.get('description', '')
                        game['screenshots'] = res.get('screenshotUrls', [])[:3]
                        game['rating'] = res.get('averageUserRating', 'N/A')
                        game['status'] = 'Active'
                        
                        # Improved Apple TV support detection
                        api_devices = res.get('supportedDevices', [])
                        
                        # Normalize API device names
                        normalized_devices = set()
                        for d in api_devices:
                            if 'iPhone' in d: normalized_devices.add('iPhone')
                            elif 'iPad' in d: normalized_devices.add('iPad')
                            elif 'AppleTV' in d: normalized_devices.add('AppleTV')
                            elif 'Mac' in d: normalized_devices.add('Mac')
                        
                        # Merge with existing devices (from wiki_parser) if API returns empty
                        devices = list(normalized_devices) if normalized_devices else game.get('devices', [])
                        
                        is_plus_game = title.endswith('+')
                        has_tv_screenshots = bool(res.get('appletvScreenshotUrls') or res.get('screenshotUrlsForTv'))
                        has_tv_device = 'AppleTV' in devices
                        is_atv_confirmed = title.lower() in atv_confirmed
                        
                        if has_tv_screenshots or has_tv_device or is_atv_confirmed or not is_plus_game:
                             if 'AppleTV' not in devices:
                                 devices.append('AppleTV')
                        
                        game['devices'] = sorted(list(set(devices)))
                    else:
                        print(f"  Not found on App Store: {title}")
                        game['icon'] = "" # Mark as tried
                        game['status'] = 'Left Arcade'
                        if not game.get('url') or 'itunes.apple.com' in game.get('url', ''):
                             game['url'] = f"https://www.google.com/search?q={urllib.parse.quote(title + ' game')}"
                
                print(f"Processed: {title}")
                if (i+1) % 5 == 0:
                    with open(file_path, 'w') as f:
                        json.dump(games, f, indent=2)
                
                # Slower for Search API
                time.sleep(random.uniform(2, 5)) 

            except urllib.error.HTTPError as e:
                if e.code == 403:
                    print("ERROR: Rate limited (403). Stopping search. Try again in an hour.")
                    break
                else:
                    print(f"Error {e.code} for {title}")
            except Exception as e:
                print(f"Error for {title}: {e}")

    with open(file_path, 'w') as f:
        json.dump(games, f, indent=2)
    print("Enrichment run finished.")

if __name__ == "__main__":
    enrich()
