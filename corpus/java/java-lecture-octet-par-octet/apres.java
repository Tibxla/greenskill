import java.io.BufferedInputStream;
import java.io.FileInputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Random;

class Main {
    public static void main(String[] args) throws IOException, NoSuchAlgorithmException {
        Path file = Path.of("empreintes.bin");
        byte[] block = new byte[128 * 1024];
        Random random = new Random(42);
        MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
        try (var output = Files.newOutputStream(file)) {
            for (int i = 0; i < 1024; i++) {
                random.nextBytes(block);
                output.write(sha256.digest(block));
            }
        }

        long fingerprint = 0;
        try (var input = new BufferedInputStream(new FileInputStream(file.toFile()))) {
            int value;
            while ((value = input.read()) != -1) {
                fingerprint = 31 * fingerprint + value;
            }
        }
        System.out.println(fingerprint);
    }
}
