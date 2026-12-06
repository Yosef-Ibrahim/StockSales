let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/SegmentMapStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PartitionStorageID", Int64.Type}, {"Type", type text}, {"RecordCount", type text}, {"SegmentCount", type text}, {"RecordsPerSegment", type text}})
in
    Typed