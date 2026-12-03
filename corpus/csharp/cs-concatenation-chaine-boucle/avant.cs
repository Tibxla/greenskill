#:property PublishAot=false

const int reportCount = 100_000;
string[] fields = ["gare,", "ligne,", "zone,", "arrêt,"];
ulong checksum = 14695981039346656037UL;
for (int report = 0; report < reportCount; report++)
{
    string row = "";
    for (int field = 0; field < 160; field++)
    {
        row += fields[(report + field) % fields.Length];
    }

    foreach (char character in row)
    {
        checksum = unchecked((checksum ^ character) * 1099511628211UL);
    }
}
Console.WriteLine(checksum);
