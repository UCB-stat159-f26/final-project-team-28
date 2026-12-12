# Does traffic enforcement in Berkeley match traffic danger?

[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-team-28/main)

STAT 159/259 final project, Team 28.
Website: https://ucb-stat159-f26.github.io/final-project-team-28/

## Motivation

Traffic stops are usually justified as a road-safety tool.
If that is their purpose, stops should concentrate where and when people actually get hurt, and where residents report dangerous driving.
We use three datasets from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search) to check whether they do.

## Research questions

| Dataset | Questions | Notebook |
| --- | --- | --- |
| Collision Data | Where and when do injury collisions concentrate, and are the hotspots stable from year to year? How do collisions involving pedestrians and cyclists differ from vehicle-only collisions in location, timing, severity, and primary cause? | `notebooks/01_collisions.ipynb` |
| Stop Data | Where and when do traffic stops concentrate, and has that pattern shifted over the years? Which violations are drivers stopped for, and how do outcomes (warning, citation, arrest) vary by violation type and time of day? | `notebooks/02_stops.ipynb` |
| Calls for Service | Where and when do traffic-related calls from the public concentrate? How have the volume and mix of traffic-related calls changed over time, by season and by year? | `notebooks/03_calls_for_service.ipynb` |
| All three | Do stops line up with collisions and calls in space and time? | `notebooks/04_enforcement_vs_danger.ipynb` |

`main.ipynb` is the report. It discusses the results using the saved figures and tables.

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
