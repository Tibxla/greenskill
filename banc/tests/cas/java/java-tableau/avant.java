class Main {
    public static void main(String[] args) {
        byte[] values = new byte[32 * 1024 * 1024];
        for (int i = 0; i < values.length; i += 4096) values[i] = 1;
        int sum = 0;
        for (byte value : values) sum += value;
        System.out.println(sum);
    }
}
