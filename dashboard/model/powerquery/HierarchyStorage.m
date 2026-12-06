let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/HierarchyStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"HierarchyID", Int64.Type}, {"Name", type text}, {"LevelDefinition", type text}, {"MaterializationType", type text}, {"StructureType", type text}, {"SystemTableID", Int64.Type}})
in
    Typed