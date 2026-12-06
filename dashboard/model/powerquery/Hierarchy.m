let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Hierarchy.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TableID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"IsHidden", type text}, {"State", type text}, {"HierarchyStorageID", Int64.Type}, {"ModifiedTime", type text}, {"StructureModifiedTime", type text}, {"RefreshedTime", type text}, {"DisplayFolder", type text}, {"HideMembers", type text}, {"LineageTag", type text}, {"SourceLineageTag", type text}})
in
    Typed