import re

with open('data/fandom_list.html', 'r') as f:
    content = f.read()

# Regular expression to find table rows and extract columns
# This is a simplified parser for the Fandom wiki table structure
rows = re.findall(r'<tr>(.*?)</tr>', content, re.DOTALL)

games = []
for row in rows:
    cols = re.findall(r'<td.*?>(.*?)</td>', row, re.DOTALL)
    if len(cols) >= 3:
        # Clean up tags from columns
        title = re.sub(r'<.*?>', '', cols[0]).strip()
        developer = re.sub(r'<.*?>', '', cols[1]).strip()
        publisher = re.sub(r'<.*?>', '', cols[2]).strip()
        if title and developer:
            games.append({'title': title, 'developer': developer, 'publisher': publisher})

import json
print(json.dumps(games, indent=2))
