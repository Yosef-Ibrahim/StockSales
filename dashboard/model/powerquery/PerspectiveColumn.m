let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/PerspectiveColumn.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PerspectiveTableID", Int64.Type}, {"ColumnID", Int64.Type}, {"ModifiedTime", type text}})
in
    Typed