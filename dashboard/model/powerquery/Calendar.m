let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Calendar.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TableID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"LineageTag", type text}, {"SourceLineageTag", type text}, {"ModifiedTime", type text}})
in
    Typed