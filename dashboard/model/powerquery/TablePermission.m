let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/TablePermission.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"RoleID", Int64.Type}, {"TableID", Int64.Type}, {"FilterExpression", type text}, {"ModifiedTime", type text}, {"State", type text}, {"ErrorMessage", type text}, {"MetadataPermission", type text}})
in
    Typed