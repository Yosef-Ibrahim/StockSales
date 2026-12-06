let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/PackageObjectReference.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PackageID", Int64.Type}, {"ObjectID", Int64.Type}, {"ObjectType", type text}, {"ModifiedTime", type text}})
in
    Typed