#:property PublishAot=false

using System.Security.Cryptography;

const string path = "releves.csv";
File.WriteAllText(path, "");
for (int station = 0; station < 42_000; station++)
{
    var readings = Enumerable.Range(0, 256).Select(sample => (station + sample) % 1024);
    string row = string.Join(',', readings);
    File.AppendAllText(path, row + "\n");
}

using var input = File.OpenRead(path);
Console.WriteLine(Convert.ToHexString(SHA256.HashData(input)));
