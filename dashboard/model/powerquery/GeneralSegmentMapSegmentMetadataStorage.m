let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/GeneralSegmentMapSegmentMetadataStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"SegmentMapStorageID", Int64.Type}, {"RecordCount", type text}, {"Ordinal", type text}})
in
    Typed