let
    Source = Csv.Document(File.Contents("D:/Self Study programming/DEPI/graduation project/dashboard/exports/RoleMembership.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"ID", Int64.Type}, {"RoleID", Int64.Type}, {"MemberName", type text}, {"MemberID", Int64.Type}, {"IdentityProvider", type text}, {"MemberType", type text}, {"ModifiedTime", type text}})
in
    Typed