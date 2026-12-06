let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/DeltaTableColumnStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnStorageID", Int64.Type}, {"UncompressedSize", type text}, {"MinCardinality", type text}, {"MaxCardinality", type text}})
in
    Typed