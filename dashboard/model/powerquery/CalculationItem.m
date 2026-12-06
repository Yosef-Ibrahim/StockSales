let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/CalculationItem.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"CalculationGroupID", Int64.Type}, {"FormatStringDefinitionID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"ModifiedTime", type text}, {"State", type text}, {"ErrorMessage", type text}, {"Expression", type text}, {"Ordinal", type text}})
in
    Typed