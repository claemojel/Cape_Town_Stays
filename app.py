from __future__ import annotations

import ast
from datetime import date, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer


PROJECT_ROOT = Path(__file__).resolve().parent
SILVER_DIR = PROJECT_ROOT / "data" / "silver"
AIRBNB_BOUNDARIES = PROJECT_ROOT / "data" / "bronze" / "inside_airbnb" / "neighbourhoods.geojson"

st.set_page_config(
    page_title="Cape Town Stays",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; }
    [data-testid="stMetric"] {
        background: white; border: 1px solid #e7ebf2; padding: 1rem;
        border-radius: 0.75rem;
    }
    div[data-testid="stVerticalBlock"] div[data-testid="stAlert"] { border-radius: 0.65rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading prepared project data...")
def load_outputs() -> tuple[
    pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, gpd.GeoDataFrame
]:
    required = {
        "listings": SILVER_DIR / "airbnb_listings_with_suburb_context.parquet",
        "monthly": SILVER_DIR / "calendar_monthly_availability.parquet",
        "reviews": SILVER_DIR / "airbnb_listing_monthly_review_counts.parquet",
        "suburbs": SILVER_DIR / "wikipedia_suburb_neighbourhoods.parquet",
        "bitmaps": SILVER_DIR / "airbnb_listing_availability_bitmap.parquet",
    }
    missing = [str(path.relative_to(PROJECT_ROOT)) for path in required.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Prepared data is missing. Run notebooks/03_data_processing.ipynb first. "
            f"Missing: {', '.join(missing)}"
        )
    if not AIRBNB_BOUNDARIES.exists():
        raise FileNotFoundError(f"Airbnb neighbourhood boundaries are missing: {AIRBNB_BOUNDARIES}")

    listings = pd.read_parquet(required["listings"]).reset_index(drop=True)
    listings["_search_row"] = np.arange(len(listings))
    monthly = pd.read_parquet(required["monthly"])
    reviews = pd.read_parquet(required["reviews"])
    suburbs = pd.read_parquet(required["suburbs"])
    bitmaps = pd.read_parquet(required["bitmaps"])
    boundaries = gpd.read_file(AIRBNB_BOUNDARIES)

    listings["price_zar"] = pd.to_numeric(listings["price_zar"], errors="coerce")
    for column in ("accommodates", "bedrooms", "minimum_nights", "review_scores_rating"):
        listings[column] = pd.to_numeric(listings[column], errors="coerce")
    monthly["month"] = monthly["month"].astype(str)
    reviews["month"] = reviews["month"].astype(str)
    bitmaps["calendar_start_date"] = pd.to_datetime(bitmaps["calendar_start_date"], errors="coerce").dt.date
    bitmaps["calendar_end_date"] = pd.to_datetime(bitmaps["calendar_end_date"], errors="coerce").dt.date
    return listings, monthly, reviews, suburbs, bitmaps.merge(
        listings[["listing_id", "airbnb_neighbourhood", "room_type", "accommodates", "bedrooms",
                 "price_zar", "minimum_nights", "review_scores_rating", "suburb_context",
                 "amenities", "airbnb_listing_url", "_search_row"]],
        on="listing_id",
        how="inner",
        validate="one_to_one",
    ), boundaries


def _records(value: Any) -> list[dict[str, Any]]:
    if value is None:
        return []
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, (list, tuple)):
        return []
    return [record for record in value if isinstance(record, dict)]


def suburb_context_text(value: Any) -> str:
    return " ".join(
        str(record.get("lead", ""))
        for record in _records(value)
        if record.get("lead")
    )


def suburb_names(value: Any) -> str:
    return ", ".join(
        str(record.get("suburb", ""))
        for record in _records(value)
        if record.get("suburb")
    )


def amenity_text(value: Any) -> str:
    if isinstance(value, (list, tuple, np.ndarray)):
        values = value
    elif isinstance(value, str):
        try:
            parsed = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return ""
        values = parsed if isinstance(parsed, (list, tuple)) else []
    else:
        return ""
    return " ".join(str(item) for item in values if isinstance(item, str))


@st.cache_resource(show_spinner="Preparing the stay-finder text index...")
def build_text_index() -> tuple[TfidfVectorizer, Any]:
    listings, _, _, _, _, _ = load_outputs()
    documents = [
        f"{amenity_text(amenities)} {suburb_context_text(context)}"
        for amenities, context in zip(
            listings["amenities"],
            listings["suburb_context"],
        )
    ]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=2, max_features=40000)
    return vectorizer, vectorizer.fit_transform(documents)


def apply_neighbourhood_filter(frame: pd.DataFrame, neighbourhood: str) -> pd.DataFrame:
    if neighbourhood == "All neighbourhoods":
        return frame
    return frame[frame["airbnb_neighbourhood"] == neighbourhood]


def chart_line(data: pd.DataFrame, x: str, y: str, title: str, ylabel: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(data[x], data[y], color="#167d91", linewidth=2.5, marker="o", markersize=4)
    ax.fill_between(data[x], data[y], color="#167d91", alpha=0.1)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.grid(axis="y", alpha=0.2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def render_overview(
    listings: pd.DataFrame,
    boundaries: gpd.GeoDataFrame,
    neighbourhood: str,
    room_type: str,
) -> None:
    st.title("Cape Town Stays")
    st.caption("A data-led look at short-stay listings, calendar availability, and neighbourhood context.")

    filtered = apply_neighbourhood_filter(listings, neighbourhood)
    if room_type != "All room types":
        filtered = filtered[filtered["room_type"] == room_type]
    median_price = filtered["price_zar"].median()
    median_rating = filtered["review_scores_rating"].median()
    price_coverage = filtered["price_zar"].notna().mean() if len(filtered) else 0

    metric_columns = st.columns(4)
    metric_columns[0].metric("Listings in snapshot", f"{len(filtered):,}")
    metric_columns[1].metric(
        "Median nightly price",
        f"R {median_price:,.0f}" if pd.notna(median_price) else "N/A",
        help="ZAR per night for the next available stay, including fees; not a trip quote.",
    )
    metric_columns[2].metric(
        "Median guest rating",
        f"{median_rating:.2f} / 5" if pd.notna(median_rating) else "N/A",
    )
    metric_columns[3].metric("Price coverage", f"{price_coverage:.0%}")

    left, right = st.columns([1.1, 0.9], gap="large")
    with left:
        st.subheader("Listing supply by neighbourhood")
        supply = (
            filtered.groupby("airbnb_neighbourhood", dropna=False)
            .agg(listings=("listing_id", "nunique"), median_price_zar=("price_zar", "median"))
            .reset_index()
            .sort_values("listings", ascending=False)
            .head(12)
        )
        if not supply.empty:
            fig, ax = plt.subplots(figsize=(9, 5))
            ax.barh(supply["airbnb_neighbourhood"].fillna("Not recorded")[::-1],
                    supply["listings"][::-1], color="#167d91")
            ax.set_xlabel("Listings in snapshot")
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.grid(axis="x", alpha=0.2)
            fig.tight_layout()
            st.pyplot(fig, width="stretch")
            plt.close(fig)

    with right:
        st.subheader("Room-type mix")
        mix = filtered["room_type"].fillna("Not recorded").value_counts().rename_axis("room_type").reset_index(name="listings")
        if not mix.empty:
            fig, ax = plt.subplots(figsize=(7, 5))
            ax.pie(mix["listings"], labels=mix["room_type"], autopct="%1.0f%%",
                   startangle=90, colors=["#167d91", "#58a6a6", "#f0a66a", "#d9e2ec"])
            ax.axis("equal")
            fig.tight_layout()
            st.pyplot(fig, width="stretch")
            plt.close(fig)

    st.subheader("Neighbourhood snapshot")
    if neighbourhood == "All neighbourhoods":
        area_counts = (
            filtered.groupby("airbnb_neighbourhood")["listing_id"]
            .nunique().rename("listing_count").reset_index()
        )
        area_map = boundaries.merge(
            area_counts,
            left_on="neighbourhood",
            right_on="airbnb_neighbourhood",
            how="left",
        )
        area_map["listing_count"] = area_map["listing_count"].fillna(0)
        fig, ax = plt.subplots(figsize=(10, 7))
        area_map.plot(
            column="listing_count",
            cmap="GnBu",
            linewidth=0.35,
            edgecolor="white",
            legend=True,
            ax=ax,
            missing_kwds={"color": "#e6eaf0"},
        )
        ax.set_axis_off()
        ax.set_title("Listings by mapped Airbnb neighbourhood", loc="left", fontsize=13, fontweight="bold")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)
        st.caption("Shaded areas show aggregated counts; no listing locations are shown.")
    else:
        st.info("Select “All neighbourhoods” in the sidebar to see the city-level boundary map.")

    st.info(
        "This is a 23 September 2026 snapshot, not live inventory. Prices are listed asking prices in ZAR, "
        "not realized revenue. Calendar dates marked unavailable may be booked or host-blocked; "
        "they are not confirmed occupancy."
    )


def render_availability(
    listings: pd.DataFrame,
    monthly: pd.DataFrame,
    neighbourhood: str,
    room_type: str,
) -> None:
    st.title("Calendar availability")
    st.caption("Monthly share of valid calendar days marked unavailable, weighted by calendar-day counts.")
    filtered = listings[["listing_id", "airbnb_neighbourhood", "room_type"]].copy()
    filtered = apply_neighbourhood_filter(filtered, neighbourhood)
    if room_type != "All room types":
        filtered = filtered[filtered["room_type"] == room_type]
    joined = monthly.merge(filtered[["listing_id"]], on="listing_id", how="inner", validate="many_to_one")
    if joined.empty:
        st.warning("No calendar rows match the selected filters.")
        return
    trend = (
        joined.groupby("month", as_index=False)
        .agg(unavailable_days=("unavailable_days", "sum"), valid_days=("valid_days", "sum"))
        .sort_values("month")
    )
    trend["unavailable_share"] = trend["unavailable_days"] / trend["valid_days"]
    trend["month_label"] = pd.to_datetime(trend["month"] + "-01").dt.strftime("%b %Y")
    chart_line(trend, "month_label", "unavailable_share", "Unavailable share by month", "Share of valid days")
    st.caption(
        f"Based on {joined['listing_id'].nunique():,} filtered listings and "
        f"{joined['valid_days'].sum():,} valid listing-days. The first and last months are partial."
    )
    st.warning(
        "Unavailable is not the same as booked: hosts may block dates. This chart must not be interpreted as occupancy."
    )


def render_reviews(
    monthly_reviews: pd.DataFrame,
    listings: pd.DataFrame,
    neighbourhood: str,
    room_type: str,
) -> None:
    st.title("Review activity")
    st.caption("Monthly counts of dated review events in the collected snapshot; review text is not used.")
    context = listings[["listing_id", "airbnb_neighbourhood", "room_type"]]
    context = apply_neighbourhood_filter(context, neighbourhood)
    if room_type != "All room types":
        context = context[context["room_type"] == room_type]
    selected = monthly_reviews.merge(
        context[["listing_id"]],
        on="listing_id",
        how="inner",
        validate="many_to_one",
    )
    if selected.empty:
        st.warning("No review events match the selected filters.")
        return
    trend = (
        selected.groupby("month", as_index=False)
        .agg(review_events=("review_event_count", "sum"))
        .sort_values("month")
    )
    trend["month_label"] = pd.to_datetime(trend["month"] + "-01").dt.strftime("%b %Y")
    chart_line(trend, "month_label", "review_events", "Review events over time", "Dated review events")
    st.caption(
        f"{selected['review_event_count'].sum():,} review events across "
        f"{context['listing_id'].nunique():,} filtered listings."
    )
    st.info("Review counts are not booking counts and do not reveal guest sentiment.")


def is_available_for_trip(row: pd.Series, checkin: date, checkout: date) -> bool:
    start_date = row["calendar_start_date"]
    bitmap = row["availability_bitmap"]
    if pd.isna(start_date) or not isinstance(bitmap, str):
        return False
    start_offset = (checkin - start_date).days
    end_offset = (checkout - start_date).days
    if start_offset < 0 or end_offset > len(bitmap) or end_offset <= start_offset:
        return False
    nights = bitmap[start_offset:end_offset]
    return len(nights) == end_offset - start_offset and nights.count("1") == len(nights)


def validated_airbnb_listing_url(listing_id: Any, value: Any) -> str | None:
    if not isinstance(listing_id, str) or not listing_id.isdigit() or not isinstance(value, str):
        return None
    parsed = urlparse(value)
    if (
        parsed.scheme != "https"
        or parsed.netloc != "www.airbnb.com"
        or parsed.path != f"/rooms/{listing_id}"
        or parsed.query
        or parsed.fragment
    ):
        return None
    return value


def render_stay_finder(
    listings: pd.DataFrame,
    bitmaps: pd.DataFrame,
    suburbs: pd.DataFrame,
) -> None:
    st.title("Browse Cape Town listings")
    st.caption(
        "Filter by trip dates and practical needs, browse matching listings, then open the original Airbnb page."
    )
    st.warning(
        "This app does not take bookings or payments. Confirm current details and complete any booking on Airbnb; "
        "the snapshot’s prices and availability are not booking guarantees."
    )

    first_date = min(bitmaps["calendar_start_date"])
    last_date = max(bitmaps["calendar_end_date"])
    latest_checkout = last_date + timedelta(days=1)
    default_checkin = min(first_date + timedelta(days=14), latest_checkout - timedelta(days=2))
    default_checkout = min(default_checkin + timedelta(days=3), latest_checkout)
    if default_checkout <= default_checkin:
        st.error("The calendar does not cover a multi-night trip.")
        return

    controls = st.columns(4)
    trip = controls[0].date_input(
        "Check-in and check-out",
        value=(default_checkin, default_checkout),
        min_value=first_date,
        max_value=latest_checkout,
    )
    guests = controls[1].number_input("Guests", min_value=1, max_value=16, value=2, step=1)
    max_price = int(listings["price_zar"].dropna().quantile(0.99)) if listings["price_zar"].notna().any() else 10000
    budget = controls[2].number_input(
        "Max price per night (ZAR)",
        min_value=1,
        max_value=max(max_price, 1),
        value=min(2500, max(max_price, 1)),
        step=100,
    )
    options = ["All room types"] + sorted(listings["room_type"].dropna().unique().tolist())
    chosen_room = controls[3].selectbox("Room type", options)
    wishes = st.text_input("What matters to you?", placeholder="e.g. a quiet area, Wi-Fi, or a kitchen")
    all_areas = sorted(listings["airbnb_neighbourhood"].dropna().unique().tolist())
    chosen_areas = st.multiselect("Neighbourhoods", all_areas, placeholder="Any neighbourhood")
    if not isinstance(trip, tuple) or len(trip) != 2:
        st.info("Choose both a check-in and check-out date to see matches.")
        return
    checkin, checkout = trip
    nights = (checkout - checkin).days
    if nights < 1:
        st.error("Check-out must be after check-in.")
        return

    candidates = bitmaps.copy()
    candidates = candidates[
        candidates["accommodates"].fillna(0).ge(guests)
        & candidates["price_zar"].notna()
        & candidates["price_zar"].le(budget)
        & candidates["minimum_nights"].fillna(1).le(nights)
    ]
    if chosen_room != "All room types":
        candidates = candidates[candidates["room_type"] == chosen_room]
    if chosen_areas:
        candidates = candidates[candidates["airbnb_neighbourhood"].isin(chosen_areas)]
    if candidates.empty:
        st.info("No listings match the guest, price, room, and minimum-night filters.")
        return

    available_mask = candidates.apply(is_available_for_trip, axis=1, args=(checkin, checkout))
    candidates = candidates[available_mask].copy()
    if candidates.empty:
        st.info("No matching listings are shown as available for every selected night.")
        return

    candidates["matched_suburbs"] = candidates["suburb_context"].map(suburb_names)
    candidates["search_score"] = 0.0
    if wishes.strip():
        vectorizer, matrix = build_text_index()
        query = vectorizer.transform([wishes.strip()])
        candidates["search_score"] = (
            matrix[candidates["_search_row"].to_numpy()] @ query.T
        ).toarray().ravel()
    ratings = candidates["review_scores_rating"]
    rating_component = ratings.fillna(ratings.median() if ratings.notna().any() else 0).clip(0, 5) / 5
    candidates["rank_score"] = candidates["search_score"] * 0.7 + rating_component * 0.3
    candidates = candidates.sort_values(
        ["rank_score", "review_scores_rating", "price_zar"],
        ascending=[False, False, True],
        na_position="last",
    )

    total_matches = len(candidates)
    page_controls = st.columns(2)
    page_size = page_controls[0].selectbox("Listings per page", [10, 20, 50])
    page_count = (total_matches + page_size - 1) // page_size
    page_number = page_controls[1].number_input(
        "Page",
        min_value=1,
        max_value=page_count,
        value=1,
        step=1,
    )
    first_result = (page_number - 1) * page_size
    last_result = min(first_result + page_size, total_matches)
    visible_candidates = candidates.iloc[first_result:last_result]

    st.success(f"{total_matches:,} listings match your dates and filters.")
    st.caption(
        f"Showing listings {first_result + 1:,}–{last_result:,} of {total_matches:,}. "
        "Listing IDs are kept out of the display; use each Airbnb link to check current details and book."
    )
    for rank, (_, row) in enumerate(visible_candidates.iterrows(), start=first_result + 1):
        with st.container(border=True):
            name, price, rating = st.columns([2, 1, 1])
            name.markdown(f"### Stay option {rank}")
            area = row["airbnb_neighbourhood"]
            area_label = str(area) if pd.notna(area) else "Neighbourhood not recorded"
            name.write(f"{area_label} · {row['room_type']}")
            price.metric("Nightly price", f"R {row['price_zar']:,.0f}")
            rating.metric(
                "Guest rating",
                f"{row['review_scores_rating']:.2f}/5" if pd.notna(row["review_scores_rating"]) else "Not rated",
            )
            minimum_stay = int(row["minimum_nights"]) if pd.notna(row["minimum_nights"]) else 1
            st.write(f"Capacity: up to {int(row['accommodates'])} guests · Minimum stay: {minimum_stay} night(s)")
            listing_url = validated_airbnb_listing_url(row["listing_id"], row["airbnb_listing_url"])
            if listing_url:
                st.link_button("View listing and book on Airbnb", listing_url)
            else:
                st.caption("An Airbnb listing link is unavailable for this result.")
            if row["matched_suburbs"]:
                st.caption(f"Matched suburb context (not an exact listing location): {row['matched_suburbs']}")
            context_records = _records(row["suburb_context"])
            if context_records:
                with st.expander("About the matched suburb context"):
                    for record in context_records:
                        suburb = record.get("suburb", "Suburb")
                        lead = record.get("lead", "")
                        page = suburbs.loc[suburbs["suburb"] == suburb, "page_url"]
                        url = page.iloc[0] if not page.empty else ""
                        st.markdown(f"**{suburb}**")
                        if lead:
                            st.write(lead)
                        if isinstance(url, str) and url.startswith("https://en.wikipedia.org/wiki/"):
                            st.markdown(f"[Read the Wikipedia article]({url})")
            st.caption("Prices are snapshot asking prices, not a confirmed total or booking quote.")
    st.caption("Wikipedia suburb descriptions are reused under CC BY-SA; source article links are provided above.")


def render_data_quality(
    listings: pd.DataFrame,
    suburbs: pd.DataFrame,
    monthly: pd.DataFrame,
    reviews: pd.DataFrame,
) -> None:
    st.title("Data notes & coverage")
    st.caption("The dashboard reflects an Inside Airbnb snapshot compiled 23 September 2026.")
    total = len(listings)
    price_missing = int(listings["price_zar"].isna().sum())
    rating_missing = int(listings["review_scores_rating"].isna().sum())
    no_suburb = int(listings["suburb_context"].isna().sum())
    multi_listing_proxy = int(listings["host_listing_count"].ge(5).sum())
    matched = int(suburbs["match_status"].eq("matched").sum())
    unmatched = int(suburbs["match_status"].eq("unmatched").sum())
    no_coordinates = int(suburbs["match_status"].eq("no_coordinates").sum())

    metrics = st.columns(5)
    metrics[0].metric("Listings", f"{total:,}")
    metrics[1].metric("Missing prices", f"{price_missing:,}", f"{price_missing / total:.1%} of listings")
    metrics[2].metric("Missing ratings", f"{rating_missing:,}", f"{rating_missing / total:.1%} of listings")
    metrics[3].metric("No linked suburb context", f"{no_suburb:,}", f"{no_suburb / total:.1%} of listings")
    metrics[4].metric(
        "Listings from hosts with 5+ listings",
        f"{multi_listing_proxy:,}",
        f"{multi_listing_proxy / total:.1%} of listings",
    )

    status = pd.DataFrame(
        {"Match status": ["Matched", "No polygon match", "No coordinates"], "Suburb records": [matched, unmatched, no_coordinates]}
    )
    st.subheader("Wikipedia suburb-to-neighbourhood coverage")
    st.bar_chart(status.set_index("Match status"))
    st.caption(f"{len(suburbs):,} suburb records total. The crosswalk is not one-to-one for every area.")

    st.subheader("How to read these measures")
    st.markdown(
        """
        - Prices are **ZAR per night for the next available stay, including fees**; they are not historical revenue or a trip quote.
        - A calendar date marked unavailable can be booked **or** blocked by the host. Unavailable share is not occupancy.
        - Review data contains dates only in this analysis; counts are not bookings and cannot measure sentiment.
        - Suburb context is attached at Airbnb-neighbourhood level and may be missing or ambiguous; it is not an exact listing location.
        - Host listing count is only a scale proxy: five or more listings does not prove a host is a commercial operator.
        - Charts aggregate before display; recommendation cards omit listing IDs and exact listing coordinates.
        """
    )
    st.caption(
        f"Calendar output: {monthly['valid_days'].sum():,} valid listing-days. "
        f"Review events: {reviews['review_event_count'].sum():,}. "
        "Reviewer identities and review text are not displayed."
    )
    st.markdown(
        "Sources: [Inside Airbnb](https://insideairbnb.com/get-the-data/) (CC BY 4.0); "
        "suburb descriptions from [Wikipedia](https://www.wikipedia.org/) (CC BY-SA 4.0)."
    )


def main() -> None:
    listings, monthly, reviews, suburbs, bitmaps, boundaries = load_outputs()
    pages = ["Overview", "Availability", "Review activity", "Browse listings", "Data notes"]
    page = st.sidebar.radio("Explore", pages)
    st.sidebar.divider()
    st.sidebar.caption(
        "Cape Town, South Africa · Snapshot: 23 Sep 2026\n\n"
        "Prepared data is read from data/silver; full Spark processing is not run by the dashboard."
    )

    if page == "Browse listings":
        render_stay_finder(listings, bitmaps, suburbs)
    else:
        neighbourhoods = ["All neighbourhoods"] + sorted(listings["airbnb_neighbourhood"].dropna().unique().tolist())
        room_types = ["All room types"] + sorted(listings["room_type"].dropna().unique().tolist())
        neighbourhood = st.sidebar.selectbox("Airbnb neighbourhood", neighbourhoods)
        room_type = st.sidebar.selectbox("Room type", room_types)
        if page == "Overview":
            render_overview(listings, boundaries, neighbourhood, room_type)
        elif page == "Availability":
            render_availability(listings, monthly, neighbourhood, room_type)
        elif page == "Review activity":
            render_reviews(reviews, listings, neighbourhood, room_type)
        else:
            render_data_quality(listings, suburbs, monthly, reviews)


if __name__ == "__main__":
    main()
