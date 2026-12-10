# Data

Collected files are kept out of version control; see `.gitignore` and the assignment brief for source and licence requirements.

## Wikipedia suburb collection

Run [`notebooks/02_wikipedia_scraping.ipynb`](../notebooks/02_wikipedia_scraping.ipynb) from the repository root or `notebooks/`; paths resolve to this existing `data/` directory. Set `WIKIPEDIA_CONTACT_EMAIL` in the environment before launching Jupyter, or enter the group contact email when the notebook prompts. The address is not saved in the notebook. The notebook checks Wikipedia's `robots.txt`, sends a descriptive User-Agent, waits at least one second between requests, and reuses cached pages.

- Raw page HTML and collection metadata: `data/bronze/wikipedia/suburb_pages/`
- 20-page pilot output: `data/silver/wikipedia_suburbs_sample.jsonl`
- Full output (after setting `MAX_SUBURBS = None`): `data/silver/wikipedia_suburbs.jsonl`

Derived records retain each source article URL and collection timestamp. Wikipedia text is licensed under CC BY-SA; cite source pages when reusing their content.