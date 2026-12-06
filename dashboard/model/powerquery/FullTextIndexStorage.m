let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/FullTextIndexStorage.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"FullTextIndexID", Int64.Type}, {"StorageFileID", Int64.Type}, {"DataVersion", type text}, {"ImplementationVersion", type text}, {"SourceDictionaryDataVersion", type text}})
in
    Typed