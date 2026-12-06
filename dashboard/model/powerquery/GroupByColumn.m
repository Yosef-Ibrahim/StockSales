let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/GroupByColumn.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"RelatedColumnDetailsID", Int64.Type}, {"GroupingColumnID", Int64.Type}, {"ModifiedTime", type text}})
in
    Typed