#:property PublishAot=false

using System.Text;

const int reportCount = 100_000;
string[] fields = ["gare,", "ligne,", "zone,", "arrêt,"];
long checksum = 0;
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
        checksum += character;
    }
}
Console.WriteLine(checksum);
