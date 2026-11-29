"""Open this automation on a local screen:  python3 app.py"""
from ui import serve

serve('Draft from a sheet', 'Every row marked ready becomes a structured first draft, and a finished post becomes social posts.', ['Read the topic sheet', 'Outline each ready topic', 'Turn a finished post into social posts'])
