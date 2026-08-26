# AI Adoption & Learning Explorer

AI Adoption & Learning Explorer is a single-page Streamlit dashboard for developers, educators, and data-analysis learners. It examines the 2025 Stack Overflow Developer Survey's central tension: AI adoption is high while confidence in AI accuracy is lower.

## Features

- Filter by developer status, experience, role, country, and AI usage.
- Compare current AI users with people who only plan to use AI.
- Track adoption, trust, distrust, and the adoption-versus-trust gap.
- Explore differences by experience and professional or learning status.
- Review common AI frustrations from the multi-select survey question.

Blank filters include all available values. Missing survey responses remain missing and are excluded from the relevant question denominator.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

The Streamlit entry point is `app.py`.

## Data source and preparation

Source: [Stack Overflow Developer Survey 2025](https://survey.stackoverflow.co/2025/), archived by Stack Exchange. The dashboard uses a processed CSV containing the nine fields needed for its current analysis:

`MainBranch`, `Country`, `DevType`, `YearsCode`, `LearnCodeAI`, `AISelect`, `AISent`, `AIAcc`, and `AIFrustration`.

The original survey uses `NA` for missing or skipped responses. The processed file preserves those values as missing. `AISelect` is classified into current user, plans to use, and no current or planned use. `YearsCode` is converted to numeric values and grouped into experience bands. `AIFrustration` is split on semicolons; each selected option is counted once per respondent, so those percentages are not mutually exclusive.

The survey data is provided by Stack Overflow under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/). Stack Overflow survey content and branding remain subject to their applicable terms and attribution requirements.

## Interpretation limits

The dashboard presents descriptive associations in survey responses. Results should not be interpreted as causal or predictive, and the survey sample should not be treated as a complete census of all developers.

## Deployment

Streamlit URL: **To be added after deployment**