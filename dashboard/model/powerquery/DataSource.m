let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/DataSource.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"ModelID", Int64.Type}, {"Name", type text}, {"Description", type text}, {"Type", type text}, {"ConnectionString", type text}, {"ImpersonationMode", type text}, {"Account", type text}, {"Password", type text}, {"MaxConnections", type text}, {"Isolation", type text}, {"Timeout", type text}, {"Provider", type text}, {"ModifiedTime", type text}, {"ConnectionDetails", type text}, {"Options", type text}, {"Credential", type text}, {"ContextExpression", type text}})
in
    Typed