// Create parameter DataFolder (Text), pointing at RetailIQ/reports/powerbi/data/.
// Create the following function as query LoadRetailCsv.
(TableName as text) as table =>
let
    Source = Csv.Document(File.Contents(DataFolder & TableName & ".csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Names = Table.ColumnNames(Headers),
    DateNames = List.Select(Names, each Text.EndsWith(_,"_date") or List.Contains({"date_key","month_start","week_start"},_)),
    IntegerNames = List.Select(Names,each Text.EndsWith(_,"_id") or Text.EndsWith(_,"_paise") or Text.EndsWith(_,"_qty") or List.Contains({"year","month","day_of_week","is_weekend","style_id","moq","lead_time_days","age_0_30","age_31_60","age_61_90","age_91_180","age_180_plus"},_)),
    DecimalNames = List.Select(Names,each Text.EndsWith(_,"_rate") or Text.EndsWith(_,"_margin") or List.Contains({"demand_weight","daily_demand","daily_std","days_of_cover","weeks_of_cover"},_)),
    Dates = Table.TransformColumns(Headers,List.Transform(DateNames,each {_,(v)=>if v="" then null else Date.FromText(v,[Format="yyyy-MM-dd",Culture="en-US"]),type date})),
    Typed = Table.TransformColumnTypes(Dates,List.Combine({List.Transform(IntegerNames,each {_,Int64.Type}),List.Transform(DecimalNames,each {_,type number})}),"en-US")
in Typed

// Create individual queries: = LoadRetailCsv("fact_sales"), etc.
// fact_sales already contains exactly one aggregation of observed returns per line.
// Do not merge raw fact_returns into sales again.

// Separate query fact_sales_targets_daily:
let
    Monthly = LoadRetailCsv("fact_sales_targets"),
    Dates = Table.AddColumn(Monthly,"date_key",each List.Dates([month_start],Date.DaysInMonth([month_start]),#duration(1,0,0,0))),
    Expanded = Table.ExpandListColumn(Dates,"date_key"),
    Allocated = Table.AddColumn(Expanded,"daily_target_paise",each [target_revenue_paise]/Date.DaysInMonth([month_start]),type number),
    Typed = Table.TransformColumnTypes(Allocated,{{"date_key",type date}}),
    RemovedMonthlyAmount = Table.RemoveColumns(Typed,{"target_revenue_paise"})
in RemovedMonthlyAmount

// Separate query dim_category:
let
    Products = LoadRetailCsv("dim_product"),
    Categories = Table.Distinct(Table.SelectColumns(Products,{"category"}))
in Categories
