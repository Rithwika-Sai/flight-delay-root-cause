"""Execute the full three-notebook pipeline in order and persist cell outputs.

Runs notebook code cells in-process with Agg backend (no Jupyter/ZeroMQ server needed),
recording stdout, DataFrame HTML/text results, and matplotlib figures back into the .ipynb files.

Usage:
    python run_pipeline.py
    python run_pipeline.py --raw data/raw/flights.csv
"""
from __future__ import annotations

import argparse
import ast
import base64
import contextlib
import io
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat
from nbformat.v4 import new_output

NOTEBOOKS = [
    "01_data_cleaning.ipynb",
    "02_delay_decomposition.ipynb",
    "03_root_cause_tracing.ipynb",
]


def _exec_cell(source: str, ns: dict, exec_count: int) -> list:
    outputs = []
    captured_figs: list[str] = []

    def _capture_show(*args, **kwargs):
        for fignum in plt.get_fignums():
            fig = plt.figure(fignum)
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=140, bbox_inches="tight")
            captured_figs.append(base64.b64encode(buf.getvalue()).decode("ascii"))
        plt.close("all")

    orig_show = plt.show
    plt.show = _capture_show
    stdout_buf = io.StringIO()
    last_val = None

    try:
        tree = ast.parse(source, mode="exec")
        with contextlib.redirect_stdout(stdout_buf):
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                body_stmts = ast.Module(body=tree.body[:-1], type_ignores=[])
                last_expr = ast.Expression(body=tree.body[-1].value)
                exec(compile(body_stmts, "<cell>", "exec"), ns)
                last_val = eval(compile(last_expr, "<cell>", "eval"), ns)
            else:
                exec(compile(tree, "<cell>", "exec"), ns)
    finally:
        plt.show = orig_show

    out_text = stdout_buf.getvalue()
    if out_text:
        outputs.append(new_output("stream", name="stdout", text=out_text))

    for img_b64 in captured_figs:
        outputs.append(
            new_output(
                "display_data",
                data={"image/png": img_b64, "text/plain": ["<Figure>"]},
                metadata={},
            )
        )

    if last_val is not None:
        data = {"text/plain": repr(last_val)}
        if hasattr(last_val, "_repr_html_"):
            try:
                data["text/html"] = last_val._repr_html_()
            except Exception:
                pass
        outputs.append(
            new_output("execute_result", execution_count=exec_count, data=data, metadata={})
        )

    return outputs


def execute_notebook(path: Path) -> None:
    nb = nbformat.read(path, as_version=4)
    ns: dict = {"__name__": "__main__"}
    exec_count = 0
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        exec_count += 1
        cell.execution_count = exec_count
        cell.outputs = _exec_cell(cell.source, ns, exec_count)
    nbformat.write(nb, path)


def run_all(root: Path, raw_file: Path | None = None) -> None:
    nb_dir = root / "notebooks"
    old_cwd = Path.cwd()
    old_env = os.environ.get("FLIGHT_RAW_FILE")
    if raw_file is not None:
        os.environ["FLIGHT_RAW_FILE"] = str(raw_file.resolve())

    try:
        os.chdir(nb_dir)
        for name in NOTEBOOKS:
            path = nb_dir / name
            print(f"Running {name} ...")
            execute_notebook(path)
            print(f"Finished {name}")
    finally:
        os.chdir(old_cwd)
        if old_env is None:
            os.environ.pop("FLIGHT_RAW_FILE", None)
        else:
            os.environ["FLIGHT_RAW_FILE"] = old_env


def main() -> None:
    parser = argparse.ArgumentParser(description="Run flight-delay-root-cause notebooks.")
    parser.add_argument("--raw", type=Path, default=None, help="Optional path to raw flight CSV/XLSX.")
    args = parser.parse_args()
    run_all(Path(__file__).resolve().parent, raw_file=args.raw)


if __name__ == "__main__":
    main()
