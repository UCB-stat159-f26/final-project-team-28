ENV_NAME = team28-traffic
RUN = conda run -n $(ENV_NAME) --no-capture-output

# Analysis notebooks run first (they write data/processed and figures/), then the notebooks that only read those outputs.
ANALYSIS_NOTEBOOKS = notebooks/01_collisions.ipynb \
	notebooks/02_stops.ipynb \
    notebooks/03_calls_for_service.ipynb \
	notebooks/04_enforcement_vs_danger.ipynb
REPORT_NOTEBOOKS = main.ipynb contributions.ipynb

.PHONY: env all test html clean

# env: create the conda environment, or update it if it already exists
env:
	conda env update -n $(ENV_NAME) -f environment.yml --prune
	$(RUN) python -m pip install --no-deps -e .
	$(RUN) python -m ipykernel install --user --name $(ENV_NAME) --display-name "Python ($(ENV_NAME))"


## all: execute every notebook in order
all:
	$(RUN) jupyter nbconvert --to notebook --execute --inplace \
		--ExecutePreprocessor.kernel_name=python3 \
		$(ANALYSIS_NOTEBOOKS) $(REPORT_NOTEBOOKS)


## test: run the unit tests for traffic_tools
test:
	$(RUN) pytest -v


## html: build the MyST website into _build/html
html:
	$(RUN) myst build --html


## clean: remove generated figures, processed data, and build output
clean:
	rm -rf figures/*.png figures/*.pdf data/processed/*.csv
