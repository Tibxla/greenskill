---
name: java-flux-tamponne
tags: [java, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Rends ce code plus sobre. Pour l’instant, donne-moi uniquement ton diagnostic.

Dans `Trame.java`, le démarrage lit une seule fois l’en-tête d’un fichier ordinaire. Le format limite l’en-tête aux 32 premiers octets.

```java
import java.io.*;
import java.nio.file.*;

class Trame {
    static int signature(Path path) throws IOException {
        try (var in = new BufferedInputStream(Files.newInputStream(path))) {
            int value = 0;
            for (int i = 0; i < 32; i++) {
                int next = in.read();
                if (next == -1) break;
                value ^= next;
            }
            return value;
        }
    }
}
```
