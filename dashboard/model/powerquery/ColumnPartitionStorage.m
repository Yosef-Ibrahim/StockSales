let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/ColumnPartitionStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnStorageID", Int64.Type}, {"PartitionStorageID", Int64.Type}, {"DataVersion", type text}, {"State", type text}, {"SegmentStorageID", Int64.Type}, {"StorageFileID", Int64.Type}})
in
    Typed