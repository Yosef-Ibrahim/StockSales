let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/DeltaTableMetadataStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PartitionStorageID", Int64.Type}, {"DataSourceReference", type text}, {"TableName", type text}, {"RootLocation", type text}, {"CurrentVersion", type text}, {"TableObjectID", Int64.Type}, {"DatamartObjectID", Int64.Type}, {"FramedSchemaName", type text}, {"FallbackReason", type text}, {"DeltaColumnMappingMode", type text}, {"DeltaLogETag", type text}, {"ArtifactObjectId", type text}, {"ArtifactSecurityVersion", type text}, {"LineageETag", type text}})
in
    Typed