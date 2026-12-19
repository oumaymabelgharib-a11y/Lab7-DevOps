package com.example;

public class App {
    public static String greeting() {
        return "Bonjour";
    }

    public static void main(String[] args) {
        int x = 10;
        if (x == 10) {
            System.out.println(greeting());
        }
        int y = 20;
        System.out.println("Au revoir");
    }
}
