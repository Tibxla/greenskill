import java.util.regex.Pattern;

class Main {
    private static final String FORMAT = "(?:EU|AF)-[0-9]{6,7}/[A-Z]{2}";

    public static void main(String[] args) {
        Pattern pattern = Pattern.compile(FORMAT);
        int accepted = 0;
        for (int serial = 100_000; serial < 1_250_000; serial++) {
            String reference = "EU-" + serial + (serial % 5 == 0 ? "/?" : "/OK");
            if (pattern.matcher(reference).matches()) {
                accepted++;
            }
        }
        System.out.println(accepted);
    }
}
