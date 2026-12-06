let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/CalculationExpression.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"CalculationGroupID", Int64.Type}, {"FormatStringDefinitionID", Int64.Type}, {"Description", type text}, {"Expression", type text}, {"ModifiedTime", type text}, {"State", type text}, {"ErrorMessage", type text}, {"SelectionMode", type text}})
in
    Typed