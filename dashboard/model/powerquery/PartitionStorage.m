let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/PartitionStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PartitionID", Int64.Type}, {"Name", type text}, {"StoragePosition", type text}, {"SegmentMapStorageID", Int64.Type}, {"DataObjectId", type text}, {"StorageFolderID", Int64.Type}, {"DeltaTableMetadataStorageID", Int64.Type}})
in
    Typed