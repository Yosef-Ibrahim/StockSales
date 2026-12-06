let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/CalendarColumnReference.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"CalendarColumnGroupID", Int64.Type}, {"ColumnID", Int64.Type}, {"IsPrimaryColumn", type text}, {"ModifiedTime", type text}})
in
    Typed