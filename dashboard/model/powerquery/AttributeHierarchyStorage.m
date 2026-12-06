let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/AttributeHierarchyStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"AttributeHierarchyID", Int64.Type}, {"SortOrder", type text}, {"OptimizationLevel", type text}, {"MaterializationType", type text}, {"ColumnPositionToData", type text}, {"ColumnDataToPosition", type text}, {"DistinctDataCount", type text}, {"DataVersion", type text}, {"StorageFileID", Int64.Type}, {"SystemTableID", Int64.Type}, {"HasStatistics", type text}, {"MinValue", type text}, {"MaxValue", type text}, {"StringValueMaxLength", type text}})
in
    Typed