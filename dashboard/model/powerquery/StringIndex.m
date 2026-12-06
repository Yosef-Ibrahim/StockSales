let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/StringIndex.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnID", Int64.Type}, {"State", type text}, {"StringIndexStorageID", Int64.Type}, {"ModifiedTime", type text}, {"RefreshedTime", type text}})
in
    Typed