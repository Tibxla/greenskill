import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

class Main {
    public static void main(String[] args) throws IOException {
        Path file = Path.of("releves.txt");
        String[] readings = {"nord;valide", "sud;valide", "ouest;absent"};
        try (var writer = Files.newBufferedWriter(file)) {
            for (int i = 0; i < 3_000_000; i++) {
                writer.write(readings[i % readings.length]);
                writer.newLine();
            }
        }

        long missing = 0;
        try (var reader = Files.newBufferedReader(file)) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.endsWith(";absent")) {
                    missing++;
                }
            }
        }
        System.out.println(missing);
    }
}
