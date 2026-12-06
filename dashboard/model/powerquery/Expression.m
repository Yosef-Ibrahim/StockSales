let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/Expression.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"Kind", type text}, {"Expression", type text}, {"ModifiedTime", type text}, {"QueryGroupID", Int64.Type}, {"ParameterValuesColumnID", Int64.Type}, {"MAttributes", type text}, {"LineageTag", type text}, {"SourceLineageTag", type text}, {"RemoteParameterName", type text}, {"ExpressionSourceID", Int64.Type}})
in
    Typed