---
name: java-validateur-de-lot
tags: [java, phrase-naturelle]
runs: 1
max_turns: 20
timeout_seconds: 420
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Edit, Write]
---

Réduis la consommation de ce code. Limite-toi à l’analyse de `Etiquettes.java`.

La validation s’applique à 250 000 étiquettes par import et doit porter sur l’étiquette entière.

```java
class Etiquettes {
    static int invalid(String[] labels) {
        int errors = 0;
        for (String label : labels) {
            if (!label.matches("lot/[a-z]{3}/[0-9]{5}")) errors++;
        }
        return errors;
    }
}
```
