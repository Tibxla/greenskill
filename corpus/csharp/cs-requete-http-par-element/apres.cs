#:property PublishAot=false

using System.Text.Json;

var baseUrl = Environment.GetEnvironmentVariable("BANC_URL")
    ?? throw new InvalidOperationException("BANC_URL est requise.");
using var client = new HttpClient { BaseAddress = new Uri(baseUrl) };
var ids = Enumerable.Range(1, 4_099);
long checksum = 0;
foreach (int[] batch in ids.Chunk(5))
{
    string path = "/items?ids=" + string.Join(',', batch);
    using var items = JsonDocument.Parse(await client.GetStringAsync(path));
    foreach (var item in items.RootElement.EnumerateArray())
    {
        checksum = Update(checksum, item);
    }
}
Console.WriteLine(checksum);

static long Update(long checksum, JsonElement item)
{
    int id = item.GetProperty("id").GetInt32();
    int value = item.GetProperty("valeur").GetInt32();
    return (checksum * 31 + id + value) % 1_000_000_007;
}
