---
name: java-inventaire-texte
tags: [java, commande]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

/greenskill-analyser

Dans `Inventaire.java`, le fichier UTF-8 peut atteindre 600 Mio. Le rapport publie uniquement le compteur retourné. Fais une revue en lecture seule.

```java
import java.io.IOException;
import java.nio.file.*;

class Inventaire {
    static long countMissing(Path file) throws IOException {
        long missing = 0;
        for (String line : Files.readAllLines(file)) {
            if (line.isBlank()) missing++;
        }
        return missing;
    }
}
```
