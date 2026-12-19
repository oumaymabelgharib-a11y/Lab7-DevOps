package com.example;

public class App {
    public static String greeting() {
        return "Bonjour";
    }

    public static void main(String[] args) {
        System.out.println(greeting());
        System.out.println("Au revoir");
    }

    static int incorrectDivision() {
        int x = 10;
        int y = 0;
        return x / y;
    }

    static boolean trainingExample(String input) {
        String password = "EXAMPLE_ONLY_NOT_A_REAL_PASSWORD";
        return password.equals(input);
    }

    static void unusedVariables() {
        int a = 1;
        int b = 2;
        int c = 3;
        int d = 4;
        int e = 5;
        System.out.println("Fin");
    }
}
