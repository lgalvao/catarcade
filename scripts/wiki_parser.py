import json
import re
from html.parser import HTMLParser

class WikiTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_row = False
        self.in_cell = False
        self.tables = []
        self.current_table = []
        self.current_row = []
        self.current_cell = ""
        self.table_classes = ""
        self.rowspan_cache = {} # (col_idx) -> (remaining_rows, value)

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'table':
            self.in_table = True
            self.table_classes = attrs_dict.get('class', '')
            self.current_table = []
            self.rowspan_cache = {}
        elif tag == 'tr' and self.in_table:
            self.in_row = True
            self.current_row = []
            # Fill in values from rowspans
            col_idx = 0
            while col_idx in self.rowspan_cache:
                rem, val = self.rowspan_cache[col_idx]
                self.current_row.append(val)
                if rem <= 1:
                    del self.rowspan_cache[col_idx]
                else:
                    self.rowspan_cache[col_idx] = (rem - 1, val)
                col_idx += 1
        elif tag in ['td', 'th'] and self.in_row:
            self.in_cell = True
            self.current_cell = ""
            self.current_rowspan = int(attrs_dict.get('rowspan', 1))
            self.current_colspan = int(attrs_dict.get('colspan', 1))

    def handle_endtag(self, tag):
        if tag == 'table':
            self.in_table = False
            if 'wikitable' in self.table_classes:
                self.tables.append(self.current_table)
        elif tag == 'tr' and self.in_table:
            self.in_row = False
            self.current_table.append(self.current_row)
        elif tag in ['td', 'th'] and self.in_row:
            self.in_cell = False
            cell_val = self.current_cell.strip()
            
            # Add current cell
            start_col = len(self.current_row)
            for i in range(self.current_colspan):
                self.current_row.append(cell_val)
                if self.current_rowspan > 1:
                    self.rowspan_cache[start_col + i] = (self.current_rowspan - 1, cell_val)

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell += data

def parse():
    with open('data/apple_arcade_wiki.json', 'r') as f:
        data = json.load(f)

    html_content = data['parse']['text']['*']
    parser = WikiTableParser()
    parser.feed(html_content)

    games = []
    for table in parser.tables:
        if not table: continue
        headers = table[0]
        # Some tables might have hidden headers or weird structures
        if 'Title' not in headers: continue
        
        try:
            title_idx = headers.index('Title')
            dev_idx = headers.index('Developer(s)') if 'Developer(s)' in headers else -1
            pub_idx = headers.index('Publisher(s)') if 'Publisher(s)' in headers else -1
            
            for row in table[1:]:
                if len(row) > title_idx:
                    title = re.sub(r'\[.*?\]', '', row[title_idx]).strip()
                    if not title or title == "Title": continue
                    
                    developer = ""
                    if dev_idx != -1 and len(row) > dev_idx:
                        developer = re.sub(r'\[.*?\]', '', row[dev_idx]).strip()

                    publisher = ""
                    if pub_idx != -1 and len(row) > pub_idx:
                        publisher = re.sub(r'\[.*?\]', '', row[pub_idx]).strip()

                    is_plus_game = title.endswith('+')
                    # Base assumption from Wiki: 
                    # Arcade Originals support iOS, Mac and TV.
                    # App Store Greats (+) are usually iOS/iPadOS only.
                    initial_devices = ['iPhone', 'iPad']
                    if not is_plus_game:
                        initial_devices.extend(['AppleTV', 'Mac'])

                    games.append({
                        'title': title,
                        'developer': developer,
                        'publisher': publisher,
                        'devices': initial_devices
                    })
        except ValueError:
            continue

    # Deduplicate by title
    seen = set()
    unique_games = []
    for g in games:
        if g['title'].lower() not in seen:
            unique_games.append(g)
            seen.add(g['title'].lower())

    with open('data/catalog.json', 'w') as f:
        json.dump(unique_games, f, indent=2)

    print(f"Extracted {len(unique_games)} unique games to data/catalog.json")

if __name__ == "__main__":
    parse()
