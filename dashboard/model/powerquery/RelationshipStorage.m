let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/RelationshipStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"RelationshipID", Int64.Type}, {"Name", type text}, {"DefinitionType", type text}, {"Cardinality", type text}, {"Flags", type text}, {"RelationshipIndexStorageID", Int64.Type}})
in
    Typed