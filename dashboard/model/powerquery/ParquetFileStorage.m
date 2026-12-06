let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/ParquetFileStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"DeltaTableMetadataStorageID", Int64.Type}, {"Size", type text}, {"Location", type text}, {"CreatedVersion", type text}, {"DeletedVersion", type text}, {"RowgroupCount", type text}, {"Ordinal", type text}, {"ETag", type text}, {"DeletionVectorFileLocation", type text}, {"DeletionVectorBitmapOffset", type text}, {"DeletionVectorBitmapSize", type text}, {"DeletionVectorInlineBitmap", type text}, {"DeletionVectorFileETag", type text}})
in
    Typed