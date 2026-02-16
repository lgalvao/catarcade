import json

def merge():
    with open('src/catalog.json', 'r') as f:
        catalog = json.load(f)
    
    with open('data/mackenzie.json', 'r') as f:
        mackenzie = json.load(f)
        
    mackenzie_map = {m['title'].lower(): m['url'] for m in mackenzie}
    
    updated = 0
    for g in catalog:
        if not g.get('url') or 'google.com' in g.get('url'):
            title_lower = g['title'].lower()
            if title_lower in mackenzie_map:
                g['url'] = mackenzie_map[title_lower]
                updated += 1
                
    with open('src/catalog.json', 'w') as f:
        json.dump(catalog, f, indent=2)
        
    print(f"Updated {updated} games with URLs from Mackenzie repo.")

if __name__ == "__main__":
    merge()
