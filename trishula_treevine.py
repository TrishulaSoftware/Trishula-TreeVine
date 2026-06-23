#!/usr/bin/env python3
"""
trishula_treevine.py
Trishula Sovereign Tooling Suite — AST Matplotlib Plot Mutator

Rewrites python plotting scripts at the AST level to inject styling,
themes, and color schemes dynamically without visual generative AI dependencies.
"""

import ast
import sys
import argparse
import subprocess
from pathlib import Path

THEMES = {
    "dark-neon": {
        "style": "dark_background",
        "colors": ["#00FFCC", "#FF007F", "#39FF14", "#FFFF00", "#00FFFF"],
        "font_family": "monospace",
        "title_color": "#FF007F"
    },
    "minimal-light": {
        "style": "classic",
        "colors": ["#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD"],
        "font_family": "sans-serif",
        "title_color": "#333333"
    },
    "cyberpunk": {
        "style": "dark_background",
        "colors": ["#FF0055", "#00FFCC", "#9900FF", "#FFFF00", "#FF6600"],
        "font_family": "monospace",
        "title_color": "#00FFCC"
    }
}

# Helper to recursively get function/attribute names
def get_func_name(node):
    if isinstance(node, ast.Name):
        return node.id
    elif isinstance(node, ast.Attribute):
        val_name = get_func_name(node.value)
        if val_name:
            return f"{val_name}.{node.attr}"
        return node.attr
    return None

class TreeVineTransformer(ast.NodeTransformer):
    def __init__(self, theme_name):
        self.theme_name = theme_name
        self.theme = THEMES.get(theme_name, THEMES["dark-neon"])
        self.color_index = 0
        self.modified = False
        self.has_style_use = False
        self.has_matplotlib = False

    def visit_Import(self, node):
        for alias in node.names:
            if "matplotlib" in alias.name:
                self.has_matplotlib = True
        return self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module and "matplotlib" in node.module:
            self.has_matplotlib = True
        return self.generic_visit(node)

    def visit_Call(self, node):
        func_str = get_func_name(node.func)
        
        # 1. Modify existing plt.style.use(...)
        if func_str in ["plt.style.use", "style.use", "matplotlib.style.use"]:
            self.has_style_use = True
            if node.args:
                node.args[0] = ast.Constant(value=self.theme["style"])
                self.modified = True
            return node

        # 2. Modify plotting calls (plot, bar, scatter, pie, etc.) to enforce colors
        if func_str in ["plt.plot", "plt.bar", "plt.barh", "plt.scatter", "plt.pie", "plt.step",
                        "plt.stackplot", "plt.fill_between", "ax.plot", "ax.bar", "ax.barh",
                        "ax.scatter", "ax.pie", "plot", "bar", "scatter"]:
            color_kw = None
            for kw in node.keywords:
                if kw.arg in ["color", "colors"]:
                    color_kw = kw
            
            target_color = self.theme["colors"][self.color_index % len(self.theme["colors"])]
            self.color_index += 1
            
            if color_kw:
                color_kw.value = ast.Constant(value=target_color)
            else:
                node.keywords.append(ast.keyword(arg="color", value=ast.Constant(value=target_color)))
            self.modified = True

        # 3. Modify titles
        if func_str in ["plt.title", "ax.set_title"]:
            color_kw = None
            for kw in node.keywords:
                if kw.arg == "color":
                    color_kw = kw
            if color_kw:
                color_kw.value = ast.Constant(value=self.theme["title_color"])
            else:
                node.keywords.append(ast.keyword(arg="color", value=ast.Constant(value=self.theme["title_color"])))
            self.modified = True

        return self.generic_visit(node)

def apply_theme_to_code(code: str, theme_name: str) -> str:
    tree = ast.parse(code)
    transformer = TreeVineTransformer(theme_name)
    transformer.visit(tree)
    
    # Inject style use if it's imported but plt.style.use wasn't called
    if transformer.has_matplotlib and not transformer.has_style_use:
        # Find the last import statement to insert after
        insert_idx = 0
        for idx, node in enumerate(tree.body):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                insert_idx = idx + 1
                
        theme = THEMES.get(theme_name, THEMES["dark-neon"])
        
        # plt.style.use(...)
        style_node = ast.Expr(
            value=ast.Call(
                func=ast.Attribute(
                    value=ast.Attribute(
                        value=ast.Name(id='plt', ctx=ast.Load()),
                        attr='style',
                        ctx=ast.Load()
                    ),
                    attr='use',
                    ctx=ast.Load()
                ),
                args=[ast.Constant(value=theme["style"])],
                keywords=[]
            )
        )
        
        # plt.rcParams['font.family'] = ...
        rc_node = ast.Assign(
            targets=[
                ast.Subscript(
                    value=ast.Attribute(
                        value=ast.Name(id='plt', ctx=ast.Load()),
                        attr='rcParams',
                        ctx=ast.Load()
                    ),
                    slice=ast.Constant(value='font.family'),
                    ctx=ast.Store()
                )
            ],
            value=ast.Constant(value=theme["font_family"])
        )
        
        tree.body.insert(insert_idx, style_node)
        tree.body.insert(insert_idx + 1, rc_node)
        transformer.modified = True
        
    if transformer.modified:
        ast.fix_missing_locations(tree)
        return ast.unparse(tree)
    return code

def main():
    parser = argparse.ArgumentParser(description="Trishula-TreeVine AST Plot style mutator.")
    parser.add_argument("script", help="Path to Python plotting script.")
    parser.add_argument("-t", "--theme", default="dark-neon", choices=list(THEMES.keys()), help="Style theme.")
    parser.add_argument("-o", "--output", help="Output path for modified script.")
    parser.add_argument("-r", "--run", action="store_true", help="Execute the modified script to render plots.")
    
    args = parser.parse_args()
    
    script_path = Path(args.script)
    if not script_path.exists():
        print(f"Error: Script not found: {script_path}")
        sys.exit(1)
        
    try:
        code = script_path.read_text(encoding="utf-8")
    except Exception as e:
        print(f"Error reading script: {e}")
        sys.exit(1)
        
    modified_code = apply_theme_to_code(code, args.theme)
    
    out_path = Path(args.output) if args.output else script_path
    try:
        out_path.write_text(modified_code, encoding="utf-8")
        print(f"[MUTATED] Successfully applied theme '{args.theme}' to: {out_path.name}")
    except Exception as e:
        print(f"Error writing output: {e}")
        sys.exit(1)
        
    if args.run:
        print(f"[RUN] Executing modified script: {out_path.name}...")
        try:
            res = subprocess.run([sys.executable, str(out_path)], capture_output=True, text=True)
            if res.returncode == 0:
                print("[SUCCESS] Script executed successfully.")
                if res.stdout:
                    print(res.stdout)
            else:
                print(f"[FAILED] Script failed with return code {res.returncode}")
                if res.stderr:
                    print(res.stderr)
        except Exception as e:
            print(f"Error executing script: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
