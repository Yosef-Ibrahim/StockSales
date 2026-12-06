let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/DictionaryStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnStorageID", Int64.Type}, {"Type", type text}, {"DataType", type text}, {"DataVersion", type text}, {"BaseId", type text}, {"Magnitude", type text}, {"LastId", type text}, {"IsNullable", type text}, {"IsUnique", type text}, {"IsOperatingOn32", type text}, {"DictionaryFlags", type text}, {"StorageFileID", Int64.Type}, {"Size", type text}})
in
    Typed