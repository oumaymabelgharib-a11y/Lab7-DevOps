"""Replay the two known defects from the lab without running the old application."""
from pathlib import Path
import subprocess
import tempfile

source = "src/main/java/com/example/App.java"
old = subprocess.check_output(["git", "show", "e01c0ec:" + source], text=True)
current = Path(source).read_text(encoding="utf-8")
fixture = 'String password = "EXAMPLE_ONLY_NOT_A_REAL_PASSWORD";'
if fixture not in old or "EXAMPLE_ONLY_NOT_A_REAL_PASSWORD" in current:
    raise SystemExit("Unexpected hard-coded example in the lab comparison")
print("Hard-coded example present only in the historical fixture")

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "App.java").write_text(old, encoding="utf-8")
    (root / "Probe.java").write_text("""
package com.example;

public class Probe {
    public static void main(String[] args) {
        try {
            App.incorrectDivision();
            throw new AssertionError("Expected a division by zero");
        } catch (ArithmeticException expected) {
            System.out.println("Historical division by zero reproduced");
        }
    }
}
""", encoding="utf-8")
    subprocess.run(["javac", "--release", "17", "-d", ".", "App.java", "Probe.java"],
                   cwd=root, check=True)
    subprocess.run(["java", "-cp", ".", "com.example.Probe"], cwd=root, check=True)
