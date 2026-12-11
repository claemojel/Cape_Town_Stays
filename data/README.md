# Data

Collected source files and unrelated intermediate outputs are kept out of version control. The small set of prepared dashboard datasets and neighbourhood boundaries are allowlisted for deployment; see `.gitignore` and the assignment brief for source and licence requirements.

## Inside Airbnb

The bronze files are from the Cape Town snapshot compiled on **23 September 2026**:

- `listings.csv.gz`: 27,760 listings. Prices use the local currency, **South African rand (ZAR)**. The `$` character in the raw export is a formatting quirk and does not mean US dollars. For this post-March-2026 snapshot, the data dictionary describes `price` as the per-night cost for the next available stay, including fees. There are 2,808 listings without a price.
- `calendar.csv.gz`: 10,132,401 listing-date rows covering 25 September 2026 through 26 September 2027. `available = f` means unavailable, but does not tell us whether a date was booked or blocked by the host.
- `reviews.csv.gz`: 768,995 review rows dated 15 June 2010 through 26 September 2026. Review text may include personal information; do not report identifying details.
- `neighbourhoods.geojson`: 116 neighbourhood boundary features.

These are counts from the downloaded files, not guarantees of active listings or bookings. Check the [Inside Airbnb data dictionary](https://insideairbnb.com/get-the-data/) for column definitions and cite Inside Airbnb with the snapshot date. The data is provided under CC BY 4.0.

## Wikipedia suburb collection

Run [`notebooks/02_wikipedia_scraping.ipynb`](../notebooks/02_wikipedia_scraping.ipynb) from the repository root or `notebooks/`; paths resolve to this existing `data/` directory. Set `WIKIPEDIA_CONTACT_EMAIL` in the environment before launching Jupyter, or enter the group contact email when the notebook prompts. The address is not saved in the notebook. The notebook checks Wikipedia's `robots.txt`, sends a descriptive User-Agent, waits at least one second between requests, and reuses cached pages.

- Raw page HTML and collection metadata: `data/bronze/wikipedia/suburb_pages/`
- Full suburb output: `data/silver/wikipedia_suburbs.jsonl` (158 pages collected; two listed articles do not provide coordinates)
- The 20-page pilot remains at `data/silver/wikipedia_suburbs_sample.jsonl` for reference

Derived records retain each source article URL and collection timestamp. Wikipedia text is licensed under CC BY-SA; cite source pages when reusing their content.

## Initial processing

Run [`notebooks/03_data_processing.ipynb`](../notebooks/03_data_processing.ipynb) with the `bda` kernel and Java 17 or newer. It writes privacy-safe Parquet outputs into this silver folder: cleaned listing attributes with validated official Airbnb URLs for visitor click-through, review dates without reviewer details or text, listing-month review-event counts, the suburb-to-neighbourhood mapping, listings with suburb context, monthly calendar availability, and a compact exact-date availability bitmap. The completed spatial join matched 151 suburb points, found five without a polygon match, and retained two with missing coordinates; 1,663 Airbnb listings had no linked suburb context. Availability means the share of dates marked unavailable, not confirmed occupancy.

Run the interactive dashboard from the project root with `streamlit run app.py` after installing the dependencies in `requirements.txt`. Visitors can browse paginated, date-filtered matches and open the original Airbnb listing to confirm current details and book there. The stay-matcher ranks filtered listings using amenities, public suburb context, and review scores; text features from reviews and listing descriptions are not yet included.