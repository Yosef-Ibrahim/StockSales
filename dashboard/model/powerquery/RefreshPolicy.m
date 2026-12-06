let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/RefreshPolicy.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"TableID", Int64.Type}, {"PolicyType", type text}, {"RollingWindowGranularity", type text}, {"RollingWindowPeriods", type text}, {"IncrementalGranularity", type text}, {"IncrementalPeriods", type text}, {"IncrementalPeriodsOffset", type text}, {"PollingExpression", type text}, {"SourceExpression", type text}, {"Mode", type text}})
in
    Typed