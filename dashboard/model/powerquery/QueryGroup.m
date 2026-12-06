let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/QueryGroup.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Folder", type text}, {"Description", type text}})
in
    Typed