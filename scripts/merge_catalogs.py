import json

def merge():
    with open('data/catalog.json', 'r') as f:
        wiki_games = json.load(f)
    
    with open('data/itunes_arcade.json', 'r') as f:
        itunes_games = json.load(f)
    
    # Create a lookup by title (lowercase)
    merged = {g['title'].lower(): g for g in wiki_games}
    
    new_count = 0
    for ig in itunes_games:
        title_lower = ig['title'].lower()
        if title_lower not in merged:
            merged[title_lower] = {
                'title': ig['title'],
                'developer': ig['developer'],
                'publisher': 'Apple Arcade' # Default for itunes found
            }
            new_count += 1
        else:
            # Update with better info if available
            if not merged[title_lower].get('developer') and ig.get('developer'):
                merged[title_lower]['developer'] = ig['developer']

    final_list = sorted(merged.values(), key=lambda x: x['title'])
    
    with open('data/catalog_final.json', 'w') as f:
        json.dump(final_list, f, indent=2)
    
    print(f"Merged catalog has {len(final_list)} games ({new_count} new from iTunes)")

if __name__ == "__main__":
    merge()
