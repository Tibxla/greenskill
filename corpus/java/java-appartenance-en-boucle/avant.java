import java.util.ArrayList;
import java.util.List;

class Main {
    public static void main(String[] args) {
        List<String> allowed = new ArrayList<>();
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
