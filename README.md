# Nykaa | Beauty in numbers
Independent simulation inspired by [Mansi Goel’s IKEA Gifting workflow](https://github.com/the-mansi-goel/IKEA). All purchases and IDs are synthetic. No affiliation with Nykaa. See [business requirements](BRD.md).

Open Dashboard.html in a modern browser. Use Business overview to switch between buyers and rupee sales. Select a state, then open RFM analysis to compare segments. The browser's historical chart always shows the full population.

## Results and proposed experiments
12,000 customers spent ₹16,29,40,186 in this simulation. Champions account for 21.5% of buyers and 55.1% of sales. Of 5,920 inactive buyers, the 1,358 At Risk buyers generated ₹2,47,07,558 in prior sales. Prior sales are not an estimate of recoverable revenue.

|Segment in assignment order|First matching rule|Proposed test|
|---|---|---|
|Champions|R, F and M each ≥4|Early access versus regular launch|
|New|R ≥4 and one order|Post-purchase care tips|
|At Risk|R ≤2 and either F or M ≥4|Randomize replenishment reminder versus holdout and compare 30-day repeat orders|
|Lost|R =1|Test one low-cost reactivation email|
|Loyal|R ≥3, ≥3 orders and M ≥3|Trial loyalty points|
|Needs Attention|Remaining buyers|Test a second-order bundle|

Quintiles split ties by ascending ID for reproducibility. Equal purchase counts can therefore score differently. The generator samples first purchase, activity duration and order rate independently of product preference. Inactivity and revenue concentration reflect these assumptions. Early months have limited follow-up.

## Reproduce from the project root
Use Python 3.12 with pandas 2.2.3 and numpy 2.3.5. Install Jupyter if using the notebook.

1. The seeded data is included. Optionally run `python data/generate.py` to recreate raw.csv.
2. In SSMS run 01_sql/prepare.sql in a dedicated project database after editing the import path. The script replaces dbo.RetailCleaned. Export its final result with headers and ISO dates to data/RetailCleaned.csv. Expect 186,364 lines minus 750 duplicates and 400 invalid records.
3. Run 02_python/Nykaa.ipynb or `python 02_python/analyse.py`. When the SQL export exists, the script compares it against independently cleaned rows and uses the export. Otherwise it runs the pandas equivalent. Outputs are customers.csv, history.csv and Retail.csv. Run `python preview.py` to update the standalone dashboard.
4. On Windows place this folder at C:\Nykaa or update File.Contents in 03_powerbi/Nykaa.SemanticModel/model.bim with an escaped path. Open 03_powerbi/Nykaa.pbip in current Power BI Desktop with project and enhanced report format support. Refresh, import Rose.json under View → Themes and save. The editable model contains the DAX measures. build.py regenerates report source and overwrites manual edits.

Power BI displays both segment charts side by side. To add a bookmark switch, overlap the charts, hide one in Selection, capture a Display-only bookmark for each visibility state with Data disabled and insert a bookmark navigator. The browser version includes the switch. Year, quarter and month filter purchase lines. Segment and status describe the final snapshot, even for earlier purchases. Historical inactivity uses all buyers through each month-end. Power BI retains state and cohort filters for that measure, so clear segment and churn filters for an unbiased historical view.

Verified the pandas path, executed notebook, browser interactions and report definition JSON schemas. SQL Server and Power BI Desktop execution remain untested.
