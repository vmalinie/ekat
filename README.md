# ekat - heating profile from weekly electricity data

This is a Python project and Python implementation of an earlier MATLAB analysis: split a household's electricity consumption into non-heating base and heating demand, fit heating demand against outside temp, and report the result. The long-term goal is an interactive model, where user loads their own fingrid datahub export and gets a heating profile for their own house. 

## Status (10.12.2026)
Development version is based on results obtained in modeling project that calculated efficiency of Optiwatti smart heating system in one home. More information about the project in this blog text from 2024: 
<https://flaire.fi/alyjarjestelmalla-saastoa-lammityskuluissa/blogit/>

## Data
Current version uses one year of weekly electricity consumption and temperature data from July 2022 to June 2023. Data file is provided as CSV-file (52 rows, columns `week,date,kwh,temp_c`) in the repo (data/optiwatti_weekly.csv). Additionally, 12 monthly total consumption and long term average monthly temperatures of Oulu entered as literals in code.

## Method
First 8 weeks of the data are used to calculate the non-heating weekly mean base consumption. Heating usage is then calculated by subtracting base from the total consumption. Zero heating usage is forced to first 8 weeks. Heating is then fitted against the weekly average outside temperatures located close to my house. Fit is done by simple least-squares method. Note that there are two fits: before and after the installment of Optiwatti smart heating system. Installment happened just before the end of December. Non-heating period (above 14 degrees celsius average temperature) are excluded in both the beginning and the end of the whole period.

## Result
One will have a figure 1 (weekly_usage_profile.png) showing weekly total consumption and outside temperature, figure 2 (scatter_regimes.png) showing scatter plots and fitted lines for heating season before and after Optiwatti installment, and figure 3 (monthly_profile.png) showing measured monthly total consumption and modeled average consumption based on long-term average monthly temperatures of Oulu and heating profiles before and after Optiwatti installment. Note that the figures are written by the run, not committed. 
Model provides weekly numbers:

base 95.5 kWh/week

before (n=19):  a= -14.96  b= 16.96 kWh/degC-week  = 101 W/degC

after  (n=23):  a= -22.24  b= 15.02 kWh/degC-week  = 89 W/degC

and yearly modeled values: 

yearly base 4966.0 kWh

before: heating   9184 kWh | total  14150 kWh

after: heating   7780 kWh | total  12746 kWh

saving: heating 15.3 % | total 9.9 %

## Limitations
The analysis assumes the full one-year series: base consumption is the mean of the first eight weeks and heating energy is defined against it. Filtering the period would change both quantities, so the CLI currently accepts only --input.

## What next
Short term: Provide additional figure about how Optiwatti improved consumption timing against the spot price (figure 4 in blog text).
Medium term: A later version will accept arbitrary datasets from Fingrid Datahub, where the window is a parameter rather than an assumption.

## Quickstart
Requires [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`). Python 3.12 is
installed automatically by uv.

git clone git@github.com:vmalinie/ekat.git #Fetches the repo.

cd ekat #Enters the project.

uv sync #Dependencies are declared in pyproject.toml and pinned in uv.lock use uv sync.

uv run ekat #Works beacuse of pyproject.toml. Fallback uv run python -m ekat.optiwatti

## For development
"uv run pytest -q" #tests

"uv run ekat --help" #options

## License
code MIT, data CC BY 4.0