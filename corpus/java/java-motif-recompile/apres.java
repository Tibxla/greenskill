import java.util.regex.Pattern;

class Main {
    private static final String FORMAT = "(?:EU|AF)-[0-9]{6,7}/[a-f0-9]{64}/[A-Z]{2}";
    private static final String DIGEST = "0123456789abcdef".repeat(4);

    public static void main(String[] args) {
        Pattern pattern = Pattern.compile(FORMAT);
        int accepted = 0;
        for (int serial = 750_000; serial < 1_250_000; serial++) {
            String reference = "EU-" + serial + "/" + DIGEST + (serial % 5 == 0 ? "/?" : "/OK");
            if (pattern.matcher(reference).matches()) {
                accepted++;
            }
        }
        System.out.println(accepted);
    }
}
