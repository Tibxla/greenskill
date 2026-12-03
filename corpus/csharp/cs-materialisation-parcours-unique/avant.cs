#:property PublishAot=false

var readings = Enumerable.Range(0, 48_000_000)
    .Select(index => (index % 4096) - 2048)
    .ToArray();

long total = 0;
foreach (int reading in readings)
{
    total += Math.Abs(reading);
}
Console.WriteLine(total);
