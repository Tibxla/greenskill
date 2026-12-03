import java.util.ArrayList;
import java.util.List;
import java.util.Random;

class Main {
    public static void main(String[] args) {
        int size = 6_000_000;
        Random random = new Random(42);
        List<Integer> readings = new ArrayList<>(size);
        for (int i = 0; i < size; i++) {
            readings.add(random.nextInt());
        }

        long sampleSum = 0;
        for (int i = 0; i < 15_000_000; i++) {
            sampleSum += readings.get(random.nextInt(size));
        }
        System.out.println(sampleSum);
    }
}
