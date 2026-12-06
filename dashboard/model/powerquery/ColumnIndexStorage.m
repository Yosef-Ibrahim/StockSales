let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/ColumnIndexStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnStorageID", Int64.Type}, {"StorageFileID", Int64.Type}, {"DataVersion", type text}, {"DeltaVersion", type text}, {"LastId", type text}, {"IsNullable", type text}, {"IsOperatingOn32", type text}, {"LineageETag", type text}})
in
    Typed