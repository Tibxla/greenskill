#:property PublishAot=false

var readings = Enumerable.Range(0, 32_000_000)
    .Where(reading => reading % 11 < 5);

int count = readings.Count();
long total = readings.Sum(reading => (long)reading);
int peak = readings.Max();
Console.WriteLine($"{count} {total} {peak}");
