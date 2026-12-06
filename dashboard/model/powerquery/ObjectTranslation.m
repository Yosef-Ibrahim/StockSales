let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/ObjectTranslation.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"CultureID", Int64.Type}, {"ObjectID", Int64.Type}, {"ObjectType", type text}, {"Property", type text}, {"Value", type text}, {"ModifiedTime", type text}, {"Altered", type text}})
in
    Typed