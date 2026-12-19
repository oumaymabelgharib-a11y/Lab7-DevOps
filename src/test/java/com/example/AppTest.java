package com.example;

import java.util.ArrayList;
import java.util.List;
import java.util.logging.Handler;
import java.util.logging.Logger;
import java.util.logging.LogRecord;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class AppTest {
    @Test
    void shouldSayHello() {
        assertEquals("Bonjour", App.greeting());
    }

    @Test
    void dividesNonZeroValues() {
        assertEquals(5, App.divide(10, 2));
        assertEquals(-3, App.divide(9, -3));
    }

    @Test
    void rejectsZeroBeforeComputing() {
        IllegalArgumentException error = assertThrows(IllegalArgumentException.class,
                () -> App.divide(10, 0));
        assertEquals("Diviseur nul", error.getMessage());
    }

    @Test
    void logsBothMessagesInOrder() {
        Logger logger = Logger.getLogger(App.class.getName());
        List<String> messages = new ArrayList<>();
        Handler recorder = new Handler() {
            @Override public void publish(LogRecord record) { messages.add(record.getMessage()); }
            @Override public void flush() { /* No buffer. */ }
            @Override public void close() { /* No resources. */ }
        };
        logger.addHandler(recorder);
        try {
            App.main(new String[0]);
            assertEquals(List.of("Bonjour", "Au revoir"), messages);
        } finally {
            logger.removeHandler(recorder);
        }
    }
}
