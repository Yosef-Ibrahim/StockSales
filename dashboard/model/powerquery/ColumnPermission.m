let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/ColumnPermission.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TablePermissionID", Int64.Type}, {"ColumnID", Int64.Type}, {"ModifiedTime", type text}, {"MetadataPermission", type text}})
in
    Typed