import java.util.HashSet;
import java.util.Set;

class Main {
    public static void main(String[] args) {
        Set<String> allowed = new HashSet<>();
        for (int id = 0; id < 192; id++) {
            allowed.add("station-" + id);
        }

        long accepted = 0;
        for (int sample = 0; sample < 8_000_000; sample++) {
            int id = (sample * 73) % 512;
            if (allowed.contains("station-" + id)) {
                accepted++;
            }
        }
        System.out.println(accepted);
    }
}
