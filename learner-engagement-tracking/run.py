"""Run the framework.

    python run.py                                  simulated course
    python run.py --oulad data/oulad               one OULAD course
"""

import argparse

from engagement.oulad import load_oulad
from engagement.pipeline import run
from engagement.simulate import simulate_course


def main():
    parser = argparse.ArgumentParser(description="Track learner engagement week by week.")
    parser.add_argument("--oulad", metavar="FOLDER", help="folder with the OULAD CSV files")
    parser.add_argument("--module", default="FFF")
    parser.add_argument("--presentation", default="2014J")
    parser.add_argument("--out", help="where to save results")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.oulad:
        course = load_oulad(args.oulad, args.module, args.presentation)
        out = args.out or f"results/oulad_{args.module}_{args.presentation}"
    else:
        course = simulate_course(seed=args.seed)
        out = args.out or "results/simulated"

    for heading, table in run(course, out, seed=args.seed).items():
        print(f"\n{heading}\n{table.to_string()}")
    print(f"\nSaved to {out}")


if __name__ == "__main__":
    main()
