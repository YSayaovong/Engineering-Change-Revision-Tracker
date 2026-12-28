# Engineering Revision Reporting

Requires Python 3.10+. Run these commands from this folder.

Extends the existing revision workflow engine in `src/tracker.py` instead of replacing it. Adds filtered reporting, status totals and CSV export, with creation, history and transition commands. Actor labels are not authenticated and this is not an audit-grade release system.

```powershell
python revision_dashboard.py --db demo.sqlite create P-1001 A B "Change mounting note" designer
python revision_dashboard.py --db demo.sqlite transition 1 SUBMITTED designer
python revision_dashboard.py --db demo.sqlite list --status SUBMITTED --output filtered.csv
python revision_dashboard.py --db demo.sqlite history 1
python revision_dashboard.py --db demo.sqlite summary
```
Use a new database or substitute the created ID. Output must be a new CSV. **Practice:** add filtering by exact part number and a test.

## Learning workflow

1. Run the example.
2. Read the functions in the source file and follow the variables.
3. Change one input, then predict the result before running it.
4. Add the suggested exercise and a test.

All sample data is fictional. These are offline practice tools, not approved design, CAD, ERP, or PLM systems.

## Run automated checks

`python -m unittest test_revision_dashboard.py -v`
