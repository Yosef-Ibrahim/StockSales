let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Measure.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TableID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"DataType", type text}, {"Expression", type text}, {"FormatString", type text}, {"IsHidden", type text}, {"State", type text}, {"ModifiedTime", type text}, {"StructureModifiedTime", type text}, {"KPIID", Int64.Type}, {"IsSimpleMeasure", type text}, {"ErrorMessage", type text}, {"DisplayFolder", type text}, {"DetailRowsDefinitionID", Int64.Type}, {"DataCategory", type text}, {"FormatStringDefinitionID", Int64.Type}, {"LineageTag", type text}, {"SourceLineageTag", type text}})
in
    Typed