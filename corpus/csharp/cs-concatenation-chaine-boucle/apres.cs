#:property PublishAot=false

using System.Text;

const int reportCount = 100_000;
string[] fields = ["gare,", "ligne,", "zone,", "arrêt,"];
ulong checksum = 14695981039346656037UL;
for (int report = 0; report < reportCount; report++)
{
    var builder = new StringBuilder();
    for (int field = 0; field < 160; field++)
    {
        builder.Append(fields[(report + field) % fields.Length]);
    }

    string row = builder.ToString();
    foreach (char character in row)
    {
        checksum = unchecked((checksum ^ character) * 1099511628211UL);
    }
}
Console.WriteLine(checksum);
