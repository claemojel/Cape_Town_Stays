# Cape Town Stays

This project explores short-stay accommodation in Cape Town using an Inside Airbnb snapshot and Wikipedia suburb pages. It prepares privacy-conscious analysis outputs and provides a Streamlit dashboard for market exploration and a basic stay-finder prototype.

## Run the project

1. Install the project dependencies into the Python environment used by the notebooks:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Run [`notebooks/03_data_processing.ipynb`](notebooks/03_data_processing.ipynb) from the project root using the `bda` kernel and Java 17 or newer. It reads the existing files under `data/bronze/` and writes the prepared Parquet datasets under `data/silver/`.
3. For Streamlit Cloud, include the five dashboard Parquet datasets in `data/silver/` and `data/bronze/inside_airbnb/neighbourhoods.geojson` in the repository commit. These runtime files are allowlisted in `.gitignore`; raw source files and unrelated intermediate outputs remain excluded.
4. Start the dashboard from the project root:

   ```bash
   streamlit run app.py
   ```

The dashboard uses prepared Parquet outputs; it does not rerun Spark processing when opened. Its required runtime data must be present locally and included in the repository for Streamlit Cloud deployments.

## Dashboard sections

- **Overview:** listing supply, room-type mix, asking prices, and a neighbourhood-level boundary map.
- **Availability:** monthly share of calendar days marked unavailable.
- **Review activity:** dated review-event counts; the dashboard does not display review text or reviewer details.
- **Browse listings:** filters by dates, capacity, nightly budget, room type, and neighbourhood, then pages through matches ranked using amenities, public suburb context, and ratings. Each result links to its original Airbnb page.
- **Data notes:** coverage, missing values, source notes, and interpretation caveats.

## Important limitations

- The Airbnb data is a snapshot compiled 23 September 2026. Prices are listed ZAR per night for the next available stay, including fees; they are not realized revenue or a booking quote.
- A date marked unavailable may be booked or blocked by a host. Availability is not confirmed occupancy, and the app cannot guarantee or process a booking; visitors confirm details and book on Airbnb.
- Suburb context is joined at Airbnb-neighbourhood level, may be missing or ambiguous, and does not provide an exact listing location.
- The stay finder is a prototype. Its text matching uses amenities and public suburb context; listing descriptions and review text are not yet included.
- Wikipedia article text is licensed under CC BY-SA; source article links appear with the suburb context in recommendations.

See [`data/README.md`](data/README.md) for dataset descriptions, counts, source details, and collection notes.