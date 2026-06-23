# ⚜️ Trishula-TreeVine
> **Sovereign Plot AST Theme & Style Mutator**

A lightweight, zero-dependency, pure-Python plot style mutator built entirely within the Python standard library. It parses Python plotting scripts into an Abstract Syntax Tree (AST), identifies plotting calls, and modifies style configuration parameters on the fly without heavy deep learning toolchains or GPU requirements.

---

## █ Features
* **Zero Dependencies**: Pure standard library (`ast`, `sys`, `argparse`, `subprocess`). No external OCR, computer vision, or graphics engines required.
* **AST Plot Mutator**: Modifies plotting calls (`plot`, `bar`, `scatter`, etc.) and titles in-place, changing colors and layout rules directly in the code structure.
* **Style & Font Injection**: Safely injects style settings (like dark neon, cyberpunk, or minimal light themes) and custom fonts directly into the script body after imports.
* **Perfect Precision**: Zero risk of generative AI hallucinations. Charts are mathematically and lexically perfect because the underlying plotting code is executed directly.

---

## █ Usage Reference

### Apply Theme to Script In-Place
```bash
python trishula_treevine.py chart.py --theme dark-neon
```

### Apply Theme and Save to New File
```bash
python trishula_treevine.py chart.py --theme cyberpunk --output styled_chart.py
```

### Apply Theme and Run the Script to Render
```bash
python trishula_treevine.py chart.py --theme minimal-light --run
```

---

## █ Proof of Work (Verified Console Output)
```
> python test_trishula_treevine.py
...
----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

---

## █ CI/CD Integration
This repository is configured with a GitHub Actions workflow (`.github/workflows/ci.yml`) validating AST modifications against Python versions `3.10`, `3.11`, and `3.12` on every push to the `main` branch.
