#:property PublishAot=false

var readings = Enumerable.Range(0, 32_000_000)
    .Where(reading => reading % 11 < 5);

int count = 0;
long total = 0;
int peak = int.MinValue;
foreach (int reading in readings)
{
    count++;
    total += reading;
    peak = Math.Max(peak, reading);
}
Console.WriteLine($"{count} {total} {peak}");
