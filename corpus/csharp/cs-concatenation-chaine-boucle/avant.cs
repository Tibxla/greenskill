#:property PublishAot=false

const int reportCount = 100_000;
string[] fields = ["gare,", "ligne,", "zone,", "arrêt,"];
long checksum = 0;
for (int report = 0; report < reportCount; report++)
{
    string row = "";
    for (int field = 0; field < 160; field++)
    {
        row += fields[(report + field) % fields.Length];
    }

    foreach (char character in row)
    {
        checksum += character;
    }
}
Console.WriteLine(checksum);
