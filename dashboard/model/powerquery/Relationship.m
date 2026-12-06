let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Relationship.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"IsActive", type text}, {"Type", type text}, {"CrossFilteringBehavior", type text}, {"JoinOnDateBehavior", type text}, {"RelyOnReferentialIntegrity", type text}, {"FromTableID", Int64.Type}, {"FromColumnID", Int64.Type}, {"FromCardinality", type text}, {"ToTableID", Int64.Type}, {"ToColumnID", Int64.Type}, {"ToCardinality", type text}, {"State", type text}, {"RelationshipStorageID", Int64.Type}, {"RelationshipStorage2ID", Int64.Type}, {"ModifiedTime", type text}, {"RefreshedTime", type text}, {"SecurityFilteringBehavior", type text}})
in
    Typed