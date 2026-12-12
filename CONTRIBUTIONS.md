# Contributing to Cape Town Stays

## Group 6 — Member contributions

| Team member | Work completed |
|---|---|
| Clare Atogol | Downloaded the four Inside Airbnb files, recorded the snapshot date, saved the originals in the bronze folder, and added the guest review analysis by ward. |
| Israel Chiwenga | | Hosted the interface and managed cloud bases dealing with streamlit app
| Caleb Mtambalika |  |contributed on data processing excipecially merging sturbs to wards
| Olivier ISHIMWE | | data propcessing baenchimacking what files to be used
| Ziyanda Mhlanga |  |did analysis and conntributed data processing
| Jean D Amour NIYOKWIZERA |  |scraped data from wikipedia


Thank you for your interest in contributing to **Cape Town Stays**! Contributions that improve the data pipeline, analytical quality, documentation, accessibility, and Streamlit dashboard are welcome.

This guide explains how to propose changes and work with the project responsibly.

## 1. Ways to contribute

You can contribute by:

- Fixing bugs in the data-processing pipeline or dashboard.
- Improving data validation, cleaning, and quality checks.
- Improving the analysis of short-stay accommodation in Cape Town.
- Enhancing dashboard usability, performance, and accessibility.
- Improving maps, neighbourhood context, charts, and filters.
- Improving documentation, examples, and setup instructions.
- Reporting reproducible bugs or suggesting useful features.

For substantial changes, open an issue first so the proposed approach can be discussed before significant work begins.

## 2. Getting started

### Prerequisites

The project uses Python and the dependencies listed in `requirements.txt`. The data-processing notebook also requires **Java 17 or newer** and should be run with the project's `bda` Jupyter kernel.

You will need Git and a GitHub account to submit a pull request.

### Fork and clone the repository

1. Fork the repository on GitHub.
2. Clone your fork:

   ```bash
   git clone https://github.com/<your-username>/Cape_Town_Stays.git
   cd Cape_Town_Stays
   ```

3. Add the original repository as the upstream remote:

   ```bash
   git remote add upstream https://github.com/claemojel/Cape_Town_Stays.git
   ```

4. Create and activate a working branch:

   ```bash
   git switch -c feature/short-description
   ```

### Install dependencies

Activate the Python environment you intend to use, then run:

```bash
python -m pip install -r requirements.txt
```

If you are using Conda, activate your project environment before installing the requirements.

### Run the project

From the repository root, run the data-processing notebook:

```text
notebooks/03_data_processing.ipynb
```

Use the `bda` Jupyter kernel and Java 17 or newer. The notebook reads the existing data under `data/bronze/` and writes prepared Parquet datasets under `data/silver/`.

To launch the dashboard:

```bash
streamlit run app.py
```

The dashboard reads prepared Parquet outputs; it does not run the Spark processing pipeline when it starts. Make sure the required prepared datasets are available before testing the dashboard.

## 3. Project areas

Contributions may involve the following parts of the repository:

| Area | What to consider |
| --- | --- |
| `app.py` | Streamlit dashboard, filters, visualisations, and stay-finder functionality |
| `notebooks/` | Data collection, processing, analysis, and reproducibility |
| `data/bronze/` | Source and initial-stage data; handle carefully and follow repository ignore rules |
| `data/silver/` | Prepared datasets used by the dashboard |
| `requirements.txt` | Python dependencies |
| `README.md` | Project overview, setup, usage, and limitations |

Check the current README and `.gitignore` before changing data-related workflows or adding files.

## 4. Development guidelines

Please follow these practices when making changes:

- **Keep changes focused.** A pull request should address one feature, bug, or documentation improvement where practical.
- **Write readable Python.** Use clear names, sensible function boundaries, and comments where the reasoning is not obvious.
- **Avoid unnecessary duplication.** Reuse existing project functions and conventions where appropriate.
- **Validate data assumptions.** Check data types, missing values, duplicate records, and join keys when modifying the pipeline.
- **Keep notebooks reproducible.** Explain important processing steps and avoid relying on undocumented local paths or hidden state.
- **Make dashboard changes understandable.** Use clear labels, units, captions, and explanations for charts and filters.
- **Update documentation.** If a change affects setup, outputs, dashboard behaviour, or interpretation, update the README or relevant notebook documentation.
- **Do not commit secrets.** Never add API keys, passwords, access tokens, private credentials, or personal information.

## 5. Data handling and privacy

This project analyses accommodation data and publishes summary outputs. Contributors must preserve its privacy-conscious approach.

- Follow the existing `.gitignore` rules. Do not commit raw source downloads, unrelated intermediate files, local caches, or personal environment files.
- Do not add host contact details, guest information, reviewer identities, review text, or other personal data to dashboard outputs.
- Do not expose or infer exact listing locations from neighbourhood-level data.
- Prefer aggregated, appropriately anonymised results for charts and downloadable outputs.
- Check that new joins do not accidentally expose sensitive or unnecessarily precise information.
- Retain source attribution and licensing information when using external datasets or text.
- Wikipedia-derived text must retain appropriate attribution and comply with the applicable CC BY-SA requirements. Keep source article links where the content is used.

### Runtime data files

The README identifies five dashboard Parquet datasets in `data/silver/` and `data/bronze/inside_airbnb/neighbourhoods.geojson` as runtime files that may need to be included for Streamlit Cloud deployment. These are specifically allowlisted in `.gitignore`.

Do not interpret that exception as permission to commit all raw or intermediate data. Include only the required, intended runtime files and check the README and ignore rules before committing them.

## 6. Testing your changes

Before opening a pull request:

1. Run the relevant notebook cells or application workflow affected by your changes.
2. Confirm that data-processing steps complete without errors.
3. Check that expected Parquet outputs are created and can be read.
4. If you changed the dashboard, run `streamlit run app.py` and check the affected pages, filters, charts, and user interactions.
5. Check that missing values, empty results, and unexpected input values are handled sensibly.
6. Review your Git diff to ensure that no secrets, raw data, temporary files, or unrelated notebook outputs are included.

If a check cannot be run because a dataset, service, or environment is unavailable, state that clearly in your pull request.

## 7. Commit messages and branches

Use descriptive branch names, for example:

```text
feature/dashboard-filter
fix/parquet-loading
docs/setup-instructions
```

Write concise commit messages that explain the change. A simple conventional format is encouraged:

```text
feat: add neighbourhood filter
fix: handle missing listing prices
docs: clarify data processing setup
refactor: simplify dashboard data loading
```

## 8. Submitting a pull request

1. Commit your changes:

   ```bash
   git add <files-you-changed>
   git commit -m "type: describe your change"
   ```

2. Push your branch to your fork:

   ```bash
   git push -u origin feature/short-description
   ```

3. Open a pull request against the original repository's `main` branch.
4. Complete the pull request description with:
   - **Purpose:** What problem does the change solve?
   - **Changes:** What did you modify?
   - **Testing:** What did you run, and what were the results?
   - **Data impact:** Did you add, remove, or change any datasets or generated outputs?
   - **Screenshots:** Include them for relevant dashboard or visual changes.
5. Link any related issue and respond constructively to review feedback.

Keep pull requests focused and avoid mixing unrelated changes.

## 9. Reporting bugs and requesting features

When opening an issue, provide enough information for someone else to understand and reproduce it.

For a bug report, include:

- A clear and descriptive title.
- Steps to reproduce the problem.
- What you expected to happen.
- What actually happened.
- Relevant error messages or logs, with secrets and personal information removed.
- Your operating system and relevant Python or dependency versions.
- Screenshots where they help explain a dashboard issue.

For a feature request, explain the problem or user need, the proposed improvement, and any relevant use cases. For analytical changes, describe the data assumptions and how the proposed result could be validated.

## 10. Analytical interpretation

Please be careful when changing or describing the project's findings:

- The Airbnb data is a snapshot compiled on **23 September 2026**; it should not be presented as live market data.
- Asking prices are in **ZAR per night** for the next available stay, including fees. They are not realised revenue or guaranteed booking quotes.
- Calendar dates marked unavailable do not necessarily mean confirmed occupancy; dates may also be blocked by hosts.
- Neighbourhood-level context does not establish an exact listing location.
- The stay finder is a prototype. Do not describe its text matching as a complete semantic search of listing descriptions or review text.
- Clearly distinguish observed data, estimates, assumptions, and interpretations.

If a future dataset or methodology changes these limitations, update the relevant documentation so users can understand the new coverage and assumptions.

## 11. Code of conduct

Be respectful, inclusive, and constructive. Welcome questions from contributors with different levels of experience. Critique ideas and code rather than people, explain review suggestions clearly, and help keep collaboration professional and accessible.

## 12. Questions

If you are unsure whether a change fits the project's direction, open an issue or start a discussion in the repository before doing extensive work.

Thank you for helping improve **Cape Town Stays**!
