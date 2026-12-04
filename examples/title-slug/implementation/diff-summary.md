# Diff summary — title-slug v1

Range: `baseline...impl/title-slug-v1/T03`

```
+ def slugify(title: str) -> str:
+     lowered = title.lower()
+     chars = []
+     for ch in lowered:
+         if "a" <= ch <= "z" or "0" <= ch <= "9":
+             chars.append(ch)
+         else:
+             chars.append("-")
+     collapsed = []
+     prev_hyphen = False
+     for ch in chars:
+         if ch == "-":
+             if not prev_hyphen:
+                 collapsed.append(ch)
+             prev_hyphen = True
+         else:
+             collapsed.append(ch)
+             prev_hyphen = False
+     return "".join(collapsed).strip("-")
```

Tests added (names only): `test_simple_phrase`, `test_case_invariant`,
`test_punctuation`, `test_hyphen_collapse`.

Illustrative outcomes:

| title | slug |
|-------|------|
| `Hello World` | `hello-world` |
| `Hello, world!` | `hello-world` |
| `hello -- world` | `hello-world` |
| `` | `` |
| `Été` | `t` |
