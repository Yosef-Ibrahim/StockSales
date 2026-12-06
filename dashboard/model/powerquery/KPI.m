let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/KPI.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"MeasureID", Int64.Type}, {"Description", type text}, {"TargetDescription", type text}, {"TargetExpression", type text}, {"TargetFormatString", type text}, {"StatusGraphic", type text}, {"StatusDescription", type text}, {"StatusExpression", type text}, {"TrendGraphic", type text}, {"TrendDescription", type text}, {"TrendExpression", type text}, {"ModifiedTime", type text}})
in
    Typed