# Automated Report Generation

Reads a CSV file -> analyses it -> creates charts -> outputs a PDF report.

## Setup
    pip install -r requirements.txt

## Run
    python report_generator.py
    python report_generator.py --input mydata.csv --output my_report.pdf

CSV must have columns: Date, Region, Product, Units, Revenue

## Automate (run every day at 8 AM)
Linux/Mac (cron):  `0 8 * * * cd /path/to/project && python report_generator.py`
Windows: use Task Scheduler to run the same command.
