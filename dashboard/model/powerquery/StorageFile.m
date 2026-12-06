let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/StorageFile.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"OwnerID", Int64.Type}, {"OwnerType", type text}, {"StorageFolderID", Int64.Type}, {"FileName", type text}})
in
    Typed