-- Esempio sintetico T-SQL: nessuna tabella persistente e nessun database aziendale.
-- In SSMS eseguire l'intero batch. Non usare GO tra dichiarazioni e query.
DECLARE @Orders TABLE (
    OrderId int PRIMARY KEY,
    OrderDate date NOT NULL,
    Region nvarchar(20) NOT NULL,
    Amount decimal(12,2) NOT NULL
);
INSERT INTO @Orders (OrderId, OrderDate, Region, Amount) VALUES
(1, '20260110', N'Nord', 1200.00),
(2, '20260120', N'Sud', 800.00),
(3, '20260205', N'Nord', 1500.00),
(4, '20260217', N'Sud', 900.00);
DECLARE @start date = '20260101', @end date = '20260201';
SELECT TOP (20) Region, SUM(Amount) AS TotalAmount
FROM @Orders
WHERE OrderDate >= @start AND OrderDate < @end
GROUP BY Region
ORDER BY TotalAmount DESC, Region;
-- Atteso: Nord 1200.00; Sud 800.00. Valuta: EUR.
-- Nel server MCP la sorgente sarebbe una vista approvata,
-- con binding dei parametri tramite driver e autorizzazioni effettive di sola lettura.
