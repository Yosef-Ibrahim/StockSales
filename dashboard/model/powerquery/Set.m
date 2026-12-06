let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Set.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TableID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"Expression", type text}, {"IsDynamic", type text}, {"IsHidden", type text}, {"State", type text}, {"ModifiedTime", type text}, {"StructureModifiedTime", type text}, {"ErrorMessage", type text}, {"DisplayFolder", type text}})
in
    Typed