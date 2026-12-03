class Main {
    private static final String FORMAT = "(?:EU|AF)-[0-9]{6,7}/[A-Z]{2}";

    public static void main(String[] args) {
        int accepted = 0;
        for (int serial = 100_000; serial < 1_250_000; serial++) {
            String reference = "EU-" + serial + (serial % 5 == 0 ? "/?" : "/OK");
            if (reference.matches(FORMAT)) {
                accepted++;
            }
        }
        System.out.println(accepted);
    }
}
