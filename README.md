# Does traffic enforcement in Berkeley match traffic danger?

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-team-28/main)

STAT 159/259 final project, Team 28.
Website: https://ucb-stat159-f26.github.io/final-project-team-28/

## Motivation

Traffic stops are usually justified as a road-safety tool.
If that is their purpose, stops should concentrate where and when people actually get hurt, and where residents report dangerous driving.
We use three datasets from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search) to check whether they do.

## Research questions and findings

**Collision Data** ([`01_collisions.ipynb`](notebooks/01_collisions.ipynb)):
- Where and when do injury collisions concentrate, and are the hotspots stable from year to year?
- How do collisions involving pedestrians and cyclists differ from vehicle-only collisions in location, timing, severity, and primary cause?

We find that hotspots are stable (Spearman r > 0.82 between consecutive years).
Pedestrian and bicycle collisions are about 25% of all collisions but carry a disproportionate share of serious injuries, and shift later in the day.

**Stop Data** ([`02_stops.ipynb`](notebooks/02_stops.ipynb)):
- Where and when do traffic stops concentrate, and has that pattern shifted over the years?
- Which violations are drivers stopped for, and how do outcomes (warning, citation, arrest) vary by violation type and time of day?

Stops peak late at night (9 pm to midnight), unlike collisions which peak in the afternoon rush.
About 80% are for moving violations; phone use is almost always cited, while speeding often gets a warning.

**Calls for Service** ([`03_calls_for_service.ipynb`](notebooks/03_calls_for_service.ipynb)):
- Where and when do traffic-related calls from the public concentrate?
- How have the volume and mix of traffic-related calls changed over time, by season and by year?

Calls mirror collisions almost perfectly in space and time.
Collision and hit-and-run calls grew about 5% per year; fall is the busiest season.

**Joint Analysis** ([`04_enforcement_vs_danger.ipynb`](notebooks/04_enforcement_vs_danger.ipynb)):
- Do stops line up with collisions and calls in space and time?

Enforcement broadly matches danger in space (Spearman r = 0.85-0.96), but stops are under-represented during the afternoon rush and over-represented at night.
Some cells in west Berkeley get far more stops per collision than south Berkeley or the hills.

[`main.ipynb`](main.ipynb) is the full report, discussing the results with saved figures and tables.

## Repository layout

```
├── main.ipynb                # main report (reads figures/ and data/processed/)
├── contributions.ipynb       # author contributions and reflections
├── notebooks/
│   ├── 01_collisions.ipynb
│   ├── 02_stops.ipynb
│   ├── 03_calls_for_service.ipynb
│   └── 04_enforcement_vs_danger.ipynb
├── traffic_tools/            # functions used by the notebooks
│   ├── paths.py              # repo paths (data/raw, data/processed, figures)
│   ├── utils.py              # shared grid helpers
│   ├── collisions.py
│   ├── stops.py
│   └── calls.py
├── tests/                    # pytest tests for traffic_tools
├── data/raw/                 # files as downloaded from the Berkeley Police Transparency Hub
├── data/processed/           # cleaned tables written by the notebooks
├── figures/                  # figures written by the notebooks
├── environment.yml           # conda environment
├── pyproject.toml            # makes traffic_tools installable (pip install -e .)
├── postBuild                 # binder runs this to install traffic_tools
├── Makefile                  # env, all, test, html, clean
├── myst.yml                  # website configuration
├── .github/workflows/        # builds and deploys the website to GitHub Pages
├── LICENSE                   # MIT license for code
└── LICENSE-CC-BY             # CC BY 4.0 license for text and figures
```

## Running the analysis

Requires Conda.

```bash
git clone git@github.com:UCB-stat159-f26/final-project-team-28.git
cd final-project-team-28

# create or update the team28-traffic environment
make env

# execute every notebook in order
make all

# run the unit tests
make test

# build the website into _build/html
make html
```

## License

Different parts of this repository are under different licenses, as shown below:

| Material | License |
| --- | --- |
| Code: `traffic_tools/`, `tests/`, notebook code cells, `Makefile` | MIT, see [LICENSE](LICENSE) |
| Text and figures: notebook narrative, this README, the website | CC BY 4.0, see [LICENSE-CC-BY](LICENSE-CC-BY) |
| Derived data in `data/processed/` | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| Raw data in `data/raw/` | Published by the Berkeley Police Department; subject to the terms of the Transparency Hub |
