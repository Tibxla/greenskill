import java.util.Random;

class Main {
    public static void main(String[] args) {
        int size = 6_000_000;
        Random random = new Random(42);
        int[] readings = new int[size];
        for (int i = 0; i < size; i++) {
            readings[i] = random.nextInt();
        }

        long sampleSum = 0;
        for (int i = 0; i < 15_000_000; i++) {
            sampleSum += readings[random.nextInt(size)];
        }
        System.out.println(sampleSum);
    }
}
