let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/RelationshipIndexStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"RelationshipStorageID", Int64.Type}, {"IndexType", type text}, {"Flags", type text}, {"RecordCount", type text}, {"SecondaryRecordCount", type text}, {"StorageFolderID", Int64.Type}, {"StorageFileID", Int64.Type}, {"SystemTableID", Int64.Type}, {"SecondarySystemTableID", Int64.Type}})
in
    Typed