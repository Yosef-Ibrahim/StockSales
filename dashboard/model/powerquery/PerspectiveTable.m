let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/PerspectiveTable.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PerspectiveID", Int64.Type}, {"TableID", Int64.Type}, {"IncludeAll", type text}, {"ModifiedTime", type text}})
in
    Typed