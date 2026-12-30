-- Run in a dedicated project database in SSMS, SQL Server 2019+.
-- Replace the file path with a server-readable path.
SET XACT_ABORT ON;
BEGIN TRANSACTION;
CREATE TABLE #raw (Invoice varchar(50),StockCode varchar(50),Description varchar(100),
 Quantity varchar(50),InvoiceDate varchar(50),Price varchar(50),CustomerID varchar(50),State varchar(50));
BULK INSERT #raw FROM 'C:\Nykaa\data\raw.csv'
WITH (FORMAT='CSV',FIRSTROW=2,ROWTERMINATOR='0x0a',CODEPAGE='65001');
DROP TABLE IF EXISTS dbo.RetailCleaned;
WITH ranked AS (
 SELECT *,ROW_NUMBER() OVER(PARTITION BY Invoice,StockCode,Description,Quantity,InvoiceDate,Price,CustomerID,State ORDER BY (SELECT NULL)) rn FROM #raw
), typed AS (
 SELECT TRY_CAST(Invoice AS int) Invoice,TRY_CAST(StockCode AS int) StockCode,Description,
 TRY_CAST(Quantity AS int) Quantity,
 COALESCE(TRY_CONVERT(date,InvoiceDate,23),TRY_CONVERT(date,InvoiceDate,105)) InvoiceDate,
 TRY_CAST(Price AS decimal(12,2)) Price,TRY_CAST(CustomerID AS int) CustomerID,REPLACE(State,CHAR(13),'') State
 FROM ranked WHERE rn=1
)
SELECT * INTO dbo.RetailCleaned FROM typed WHERE Invoice>0 AND StockCode>0 AND CustomerID>0
 AND InvoiceDate IS NOT NULL AND Quantity>0 AND Price>0;
CREATE UNIQUE INDEX line_key ON dbo.RetailCleaned(Invoice,StockCode);
IF (SELECT COUNT(*) FROM dbo.RetailCleaned)<>185214 THROW 50001,'Unexpected row count',1;
DROP TABLE #raw;
COMMIT;
SELECT State,COUNT(DISTINCT CustomerID) Customers,COUNT(DISTINCT Invoice) Orders,SUM(Quantity*Price) Revenue
FROM dbo.RetailCleaned GROUP BY State ORDER BY Revenue DESC;
-- Export the following result with column headers to data/RetailCleaned.csv
SELECT * FROM dbo.RetailCleaned ORDER BY Invoice,StockCode;
