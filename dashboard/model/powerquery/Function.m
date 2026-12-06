let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Function.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"Expression", type text}, {"IsHidden", type text}, {"State", type text}, {"ErrorMessage", type text}, {"ModifiedTime", type text}, {"StructureModifiedTime", type text}, {"LineageTag", type text}, {"SourceLineageTag", type text}})
in
    Typed