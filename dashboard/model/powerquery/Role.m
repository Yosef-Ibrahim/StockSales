let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Role.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"ModelPermission", type text}, {"ModifiedTime", type text}})
in
    Typed