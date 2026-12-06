let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/DataCoverageDefinition.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"PartitionID", Int64.Type}, {"Description", type text}, {"Expression", type text}, {"ModifiedTime", type text}, {"State", type text}, {"ErrorMessage", type text}})
in
    Typed