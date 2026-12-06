let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Variation.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"RelationshipID", Int64.Type}, {"DefaultHierarchyID", Int64.Type}, {"DefaultColumnID", Int64.Type}, {"IsDefault", type text}})
in
    Typed