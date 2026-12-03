#:property PublishAot=false

const int keyCount = 384;
var keys = Enumerable.Range(0, keyCount).Select(index => 2 * index).ToHashSet();
long sum = 0;
for (int reading = 0; reading < 44_000_000; reading++)
{
    int key = reading % (2 * keyCount);
    if (keys.Contains(key))
    {
        sum += key;
    }
}
Console.WriteLine(sum);
