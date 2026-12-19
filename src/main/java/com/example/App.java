package com.example;

import java.util.logging.Logger;

public final class App {
    private static final Logger LOG = Logger.getLogger(App.class.getName());

    private App() {
    }

    public static String greeting() {
        return "Bonjour";
    }

    public static int divide(int dividend, int divisor) {
        if (divisor == 0) {
            throw new IllegalArgumentException("Diviseur nul");
        }
        return dividend / divisor;
    }

    public static void main(String[] args) {
        LOG.info(greeting());
        LOG.info("Au revoir");
    }
}
