---
type: Domain
---

# <Product>

<One sentence: the product, and that this is its concepts and how they relate.>

## Overview

```mermaid
classDiagram
  direction LR
  class <CoreConcept>
  class <OtherConcept>
  <CoreConcept> "*" --> "0..1" <OtherConcept> : <relationship>
```

<A short paragraph saying, in plain words, how the core concepts fit together.>

## <Area>

```mermaid
classDiagram
  direction LR
  class <Concept> {
    <what it holds>
  }
  class <OtherConcept>
  <Concept> "*" --> "1" <OtherConcept> : <relationship>
```

### <Concept>

<What it is, in one or two sentences, naming nothing it holds.>

A <concept> holds:

- **<What it holds>:** <a few words, only where the name doesn't explain itself>

<Other facts, if any, such as how many there are, in one short paragraph.>

- **Example:** <A concrete instance.>
- **Not to be confused with:** <The nearest neighbouring concept, and how they differ.>
- **Avoid:** <Words not to use for it.>

## Open questions

### 1. <A question the person deferred; or "None." in place of every entry when none is>

<The context the question needs.>

> **Proposed:** <The answer the person's words point to, or, if nothing does, what would settle it>
>
> **Why:** <The reason, briefly.>
