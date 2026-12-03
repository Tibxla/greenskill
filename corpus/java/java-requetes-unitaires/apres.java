import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Random;
import java.util.StringJoiner;
import java.util.regex.Pattern;

class Main {
    // Le serveur du banc renvoie des objets plats dont la valeur est un entier.
    private static final Pattern VALUE = Pattern.compile("\"valeur\"\\s*:\\s*(-?\\d+)");

    private static String fetch(HttpClient client, String url) throws IOException, InterruptedException {
        var request = HttpRequest.newBuilder(URI.create(url)).GET().build();
        var response = client.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() != 200) {
            throw new IOException("Réponse HTTP " + response.statusCode());
        }
        return response.body();
    }

    // Pour chaque heure, retrouver la station ayant enregistré le débit maximal.
    private static int[] hourlyPeaks() {
        Random random = new Random(42);
        int[] stations = new int[24];
        for (int hour = 0; hour < stations.length; hour++) {
            int peak = -1;
            for (int sample = 0; sample < 800_000; sample++) {
                int flow = random.nextInt(1_000_000);
                if (flow > peak) {
                    peak = flow;
                    stations[hour] = 1 + sample % 32;
                }
            }
        }
        return stations;
    }

    public static void main(String[] args) throws IOException, InterruptedException {
        String base = System.getenv("BANC_URL");
        int[] ids = hourlyPeaks();
        long fingerprint = 0;
        try (var client = HttpClient.newHttpClient()) {
            var query = new StringJoiner(",");
            for (int id : ids) {
                query.add(Integer.toString(id));
            }
            var values = VALUE.matcher(fetch(client, base + "/items?ids=" + query));
            for (int id : ids) {
                if (!values.find()) {
                    throw new IOException("Valeur manquante pour " + id);
                }
                fingerprint = 31 * fingerprint + Integer.parseInt(values.group(1));
            }
        }
        System.out.println(fingerprint);
    }
}
