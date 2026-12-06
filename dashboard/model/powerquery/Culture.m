let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Culture.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"LinguisticMetadataID", Int64.Type}, {"ModifiedTime", type text}, {"StructureModifiedTime", type text}})
in
    Typed