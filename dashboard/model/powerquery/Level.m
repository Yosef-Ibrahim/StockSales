let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Level.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"HierarchyID", Int64.Type}, {"Ordinal", type text}, {"Name", type text}, {"Description", type text}, {"ColumnID", Int64.Type}, {"ModifiedTime", type text}, {"LineageTag", type text}, {"SourceLineageTag", type text}})
in
    Typed