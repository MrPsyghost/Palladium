# Palladium

**Palladium** is a compiled programming language designed for building AI systems and developer tools, with a focus on **performance**, **simplicity**, and **low-level control**.

It aims to sit between high-level productivity and native-speed execution — making it suitable for experimentation with custom ML pipelines, and AI infrastructure.

---

## Features

- Ahead-of-time compilation
- Strong static typing
- C-like syntax with modern function semantics
- Designed for AI-oriented tooling
- Minimal runtime overhead
- Fast native execution

---

## Example

A simple Palladium program:

```pd
fn float add(float a, float b) {
    return a + b;
}

fn main() {
    float c = add(2.4, 1.0);
    print(c);
    print("\n");

    c = add(5.2, 1.8);
    print(c);
}
```

## Output

```pd
3.400000
7.000000
```
