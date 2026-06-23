#!/usr/bin/env python3
"""
test_trishula_treevine.py
Unit tests for Trishula-TreeVine AST mutator.
"""

import unittest
from trishula_treevine import apply_theme_to_code

class TestTreeVine(unittest.TestCase):
    def test_style_modification(self):
        code = (
            "import matplotlib.pyplot as plt\n"
            "plt.style.use('ggplot')\n"
            "plt.plot([1, 2], [3, 4])\n"
        )
        mutated = apply_theme_to_code(code, "dark-neon")
        self.assertIn("'dark_background'", mutated)
        self.assertIn("'#00FFCC'", mutated)

    def test_style_injection(self):
        code = (
            "import matplotlib.pyplot as plt\n"
            "plt.plot([1, 2], [3, 4])\n"
        )
        mutated = apply_theme_to_code(code, "cyberpunk")
        self.assertIn("plt.style.use('dark_background')", mutated)
        self.assertIn("plt.rcParams['font.family'] = 'monospace'", mutated)
        self.assertIn("'#FF0055'", mutated)

    def test_multiple_plots_color_cycling(self):
        code = (
            "import matplotlib.pyplot as plt\n"
            "fig, ax = plt.subplots()\n"
            "ax.plot([1, 2])\n"
            "ax.bar([1, 2], [3, 4])\n"
        )
        mutated = apply_theme_to_code(code, "minimal-light")
        # Colors should cycle: first gets '#1F77B4', second gets '#FF7F0E'
        self.assertIn("'#1F77B4'", mutated)
        self.assertIn("'#FF7F0E'", mutated)

if __name__ == "__main__":
    unittest.main()
