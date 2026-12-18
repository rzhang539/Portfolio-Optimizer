import argparse


def brew(size):
    print(f"brewing a {size} coffee")


def clean():
    print("cleaning the machine")


parser = argparse.ArgumentParser()
parser.add_argument("--mode", choices=["brew", "clean"], required=True)
parser.add_argument("--size", choices=['small, medium', 'large'], default="medium")
args = parser.parse_args()

if args.mode == "brew":
    brew(args.size)
elif args.mode == "clean":
    clean()