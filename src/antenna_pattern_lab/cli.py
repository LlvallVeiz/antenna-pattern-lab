"""Command-line interface for antenna-pattern-lab.

Subcommands
-----------
``pattern``   compute one element antenna (dipole/monopole/Hertzian)
``array``     compute one linear array with optional steering/taper
``compare``   compare the configurations in a scenario JSON file
``report``    full report bundle (metrics + SVG plots + CSV) for a scenario
``validate``  check the models against textbook values
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import io, report, validation


def _fmt(value, template: str = "{:.3f}") -> str:
    return "n/a" if value is None else template.format(value)


def _print_metrics(label: str, m: dict) -> None:
    print(f"[{label}] kind={m['kind']}")
    print(f"  directivity      : {m['directivity_linear']:.4f} ({m['directivity_dbi']:.3f} dBi)")
    print(f"  gain             : {_fmt(m['gain_dbi'])} dBi")
    print(f"  HPBW             : {m['hpbw_deg']:.3f} deg")
    print(f"  FNBW             : {_fmt(m['fnbw_deg'])} deg")
    print(f"  sidelobe level   : {_fmt(m['sidelobe_level_db'])} dB")
    print(f"  front-to-back    : {m['front_to_back_db']:.3f} dB")
    print(f"  beam direction   : {m['beam_direction_deg']:.3f} {m['beam_direction_reference']}")


def _run_scenario(scenario: dict, outdir: str) -> dict:
    result = report.build_report(scenario, outdir)
    for item in result["analyses"]:
        _print_metrics(item["label"], item["metrics"])
        files = item["files"]
        print(f"  files            : {files['csv']}, {files['polar_svg']}, {files['cartesian_svg']}")
    print(f"report written to {Path(outdir).resolve()}")
    return result


def _cmd_pattern(args: argparse.Namespace) -> int:
    antenna: dict = {"kind": args.kind}
    if args.kind in ("dipole", "half-wave"):
        antenna["length_wl"] = args.length_wl
    if args.kind == "monopole":
        antenna["height_wl"] = args.height_wl
    if args.efficiency is not None:
        antenna["efficiency"] = args.efficiency
    scenario = {"name": args.name, "antenna": antenna}
    _run_scenario(scenario, args.outdir)
    return 0


def _cmd_array(args: argparse.Namespace) -> int:
    antenna = {
        "kind": "array",
        "elements": args.elements,
        "spacing_wl": args.spacing_wl,
        "steer_deg": args.steer_deg,
        "taper": args.taper,
    }
    if args.efficiency is not None:
        antenna["efficiency"] = args.efficiency
    scenario = {"name": args.name, "antenna": antenna}
    _run_scenario(scenario, args.outdir)
    return 0


def _cmd_compare(args: argparse.Namespace) -> int:
    scenario = io.load_scenario(args.scenario)
    result = _run_scenario(scenario, args.outdir)
    if len(result["analyses"]) > 1:
        print(f"comparison table  : {Path(args.outdir) / 'comparison.csv'}")
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    scenario = io.load_scenario(args.scenario)
    _run_scenario(scenario, args.outdir)
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    checks = validation.run_validation()
    failed = 0
    for check in checks:
        status = "PASS" if check["passed"] else "FAIL"
        if not check["passed"]:
            failed += 1
        print(
            f"{status}  {check['name']}: computed {check['computed']:.4f}, "
            f"expected {check['expected']:.4f} +/- {check['tolerance']:.4f}"
        )
    print(f"{len(checks) - failed}/{len(checks)} textbook checks passed")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="antenna-pattern-lab",
        description="Radiation-pattern laboratory for dipoles, monopoles and linear arrays.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    pattern = sub.add_parser("pattern", help="compute one element antenna")
    pattern.add_argument(
        "--kind",
        choices=["hertzian", "dipole", "half-wave", "monopole"],
        default="half-wave",
    )
    pattern.add_argument("--length-wl", type=float, default=0.5, help="dipole length in wavelengths")
    pattern.add_argument("--height-wl", type=float, default=0.25, help="monopole height in wavelengths")
    pattern.add_argument("--efficiency", type=float, default=None, help="radiation efficiency in (0, 1]")
    pattern.add_argument("--name", default="element-antenna")
    pattern.add_argument("--outdir", default="output")
    pattern.set_defaults(func=_cmd_pattern)

    array = sub.add_parser("array", help="compute one linear array")
    array.add_argument("--elements", type=int, default=8)
    array.add_argument("--spacing-wl", type=float, default=0.5)
    array.add_argument("--steer-deg", type=float, default=0.0)
    array.add_argument("--taper", choices=["uniform", "hann"], default="uniform")
    array.add_argument("--efficiency", type=float, default=None)
    array.add_argument("--name", default="linear-array")
    array.add_argument("--outdir", default="output")
    array.set_defaults(func=_cmd_array)

    compare = sub.add_parser("compare", help="compare configurations from a scenario file")
    compare.add_argument("--scenario", required=True)
    compare.add_argument("--outdir", default="output")
    compare.set_defaults(func=_cmd_compare)

    report_cmd = sub.add_parser("report", help="build a full report for a scenario file")
    report_cmd.add_argument("--scenario", required=True)
    report_cmd.add_argument("--outdir", default="output")
    report_cmd.set_defaults(func=_cmd_report)

    validate = sub.add_parser("validate", help="check models against textbook values")
    validate.set_defaults(func=_cmd_validate)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
