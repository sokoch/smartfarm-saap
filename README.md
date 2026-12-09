
# SmartFarm Analytics and Automation Platform (SAAP)

A low-cost, Python-based, object-oriented decision support system for
small-scale farmers in Uganda. Built for CSC8101 Object-Oriented Programming,
MSc Data Science and Analytics, Uganda Christian University.

## Features

- **Data ingestion** from simulated sensors, manual entry, and a mock weather API
- **Rule-based analytics** for drought stress, irrigation scheduling, and pest risk
- **Alerting** via console and file (simulated SMS/email)
- **Interactive Streamlit dashboard** with matplotlib visualisations
- **Configurable thresholds** in `config/rules.json` — no code changes needed

## Architecture

Four layers, following Clean Architecture principles:

