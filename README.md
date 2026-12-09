# ekat - heating profile from weekly electricity data

This is a Python project and Python implementation of an earlier MATLAB analysis: split a household's electricity consumption into non-heating base and heating demand, fit heating demand against outside temp, and report the result. The long-term goal is an interactive model, where user loads their own fingrid datahub export and gets a heating profile for their own house. 

## Status (9.12.2026)
Development version is based on results obtained in modeling project that calculated efficiency of Optiwatti smart heating system in one home. More information about the project in this blog text from 2024: 
<https://flaire.fi/alyjarjestelmalla-saastoa-lammityskuluissa/blogit/>

## Data
Current version uses one year of weekly electricity consumption and temperature data from July 2022 to June 2023. Data file is provided as CSV-file (52 rows, columns `week,date,kwh,temp_c`) in the repo (data/optiwatti_weekly.csv). 

## Method
First 8 weeks of the data are used to calculate the non-heating weekly mean base consumption. Heating usage is then calculated by subtracting base from the total consumption. Zero heating usage is forced to first 8 weeks. Heating is then fitted against the weekly average outside temperatures located close to my house (undisclosed). Fit is done by simple least-squares method. 

## Result
One will have a figure (weekly_usage_profile.png) showing weekly total consumption and outside temperature. Note that the figure is written by the run, not committed. Model provides numbers of weekly base consumption (95.5 kwh/week), yearly heating consumption (both absolute 8033 kwh and relative 62%) and fit parameters intercept (a=-32.1) and slope (b=13.97). 

## Limitations
The analysis assumes the full one-year series: base consumption is the mean of the first eight weeks and heating energy is defined against it. Filtering the period would change both quantities, so the CLI currently accepts only --input and --t-ref.

## What next
Short term: Provide more figures about the fit and how Optiwatti system increased heating efficiency (figures 2-4 in blog text).
Medium term: A later version will accept arbitrary datasets from Fingrid Datahub, where the window is a parameter rather than an assumption.

## Quickstart
Requires [uv](https://docs.astral.sh/uv/) (`curl -LsSf https://astral.sh/uv/install.sh | sh`). Python 3.12 is
installed automatically by uv.

git clone git@github.com:vmalinie/ekat.git #Fetches the repo.

cd ekat #Enters the project.

uv sync #Dependencies are declared in pyproject.toml and pinned in uv.lock use uv.sync.

uv run ekat #Works beacuse of pyproject.toml. Fallback uv run python -m ekat.optiwatti

## For development
"uv run pytest -q" #tests

"uv run ekat --help" #options