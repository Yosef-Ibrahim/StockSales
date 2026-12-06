let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/AlternateOf.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ColumnID", Int64.Type}, {"BaseColumnID", Int64.Type}, {"BaseTableID", Int64.Type}, {"Summarization", type text}})
in
    Typed