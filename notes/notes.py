#!/usr/bin/env python3
import argparse
from datetime import datetime
from pathlib import Path
import random
import re
import subprocess
import sys

# Default directory where notes will be saved (change this if desired)
NOTES_DIR = Path.home() / "notes"

ADJECTIVES = [
    "admiring",    "adoring",    "affectionate",    "agitated",    "amazing",    "angry",    "awesome",    "beautiful",    "blissful",    "bold",    "boring",    "brave",    "busy",    "charming",    "clever",    "cool",    "compassionate",    "competent",    "condescending",    "confident",    "cranky",    "crazy",    "dazzling",    "determined",    "distracted",    "dreamy",    "eager",    "ecstatic",    "elastic",    "elated",    "elegant",    "eloquent",    "epic",    "exciting",    "fervent",    "festive",    "flamboyant",    "focused",    "friendly",    "frosty",    "funny",    "gallant",    "gifted",    "goofy",    "gracious",    "great",    "happy",    "hardcore",    "heuristic",    "hopeful",    "hungry",    "infallible",    "inspiring",    "intelligent",    "interesting",    "jolly",    "jovial",    "keen",    "kind",    "laughing",    "loving",    "lucid",    "magical",    "mystifying",    "modest",    "musing",    "naughty",    "nervous",    "nice",    "nifty",    "nostalgic",    "objective",    "optimistic",    "peaceful",    "pedantic",    "pensive",    "practical",    "priceless",    "quirky",    "quizzical",    "recursing",    "relaxed",    "reverent",    "romantic",    "sad",    "serene",    "sharp",    "silly",    "sleepy",    "stoic",    "strange",    "stupefied",    "suspicious",    "sweet",    "tender",    "thirsty",    "trusting",    "unruffled",    "upbeat",    "vibrant",    "vigilant",    "vigorous",    "wizardly",    "wonderful",    "xenodochial",    "youthful",    "zealous",    "zen",]

SURNAMES = [
    "albattani",    "allen",    "almeida",    "antonelli",    "archimedes",    "ardinghelli",    "aryabhata",    "austin",    "babbage",    "banach",    "banzai",    "bardeen",    "bartik",    "bassi",    "beaver",    "bell",    "benz",    "bhabha",    "bhaskara",    "black",    "blackburn",    "blackwell",    "bohr",    "booth",    "borg",    "bose",    "bouman",    "boyd",    "brahmagupta",    "brattain",    "brown",    "buck",    "burnell",    "cannon",    "carson",    "cartwright",    "carver",    "cerf",    "chandrasekhar",    "chaplygin",    "chatelet",    "chatterjee",    "chebyshev",    "cohen",    "chaum",    "clarke",    "colden",    "cori",    "cray",    "curran",    "curie",    "darwin",    "davinci",    "dewdney",    "dhawan",    "diffie",    "dijkstra",    "dirac",    "driscoll",    "dubinsky",    "easley",    "edison",    "einstein",    "elbakyan",    "elgamal",    "elion",    "ellis",    "engelbart",    "euclid",    "euler",    "faraday",    "feistel",    "fermat",    "fermi",    "feynman",    "franklin",    "gagarin",    "galileo",    "galois",    "ganguly",    "gates",    "gauss",    "germain",    "goldberg",    "goldstine",    "goldwasser",    "golick",    "goodall",    "gould",    "greider",    "grothendieck",    "haibt",    "hamilton",    "haslett",    "hawking",    "hellman",    "heisenberg",    "hermann",    "herschel",    "hertz",    "heyrovsky",    "hodgkin",    "hofstadter",    "hoover",    "hopper",    "hugle",    "hypatia",    "ishizaka",    "jackson",    "jang",    "jemison",    "jennings",    "jepsen",    "johnson",    "joliot",    "jones",    "kalam",    "kapitsa",    "kare",    "keldysh",    "keller",    "kepler",    "khayyam",    "khorana",    "kilby",    "kirch",    "knuth",    "kowalevski",    "lalande",    "lamarr",    "lamport",    "leakey",    "leavitt",    "lederberg",    "lehmann",    "lewin",    "lichterman",    "liskov",    "lovelace",    "lumiere",    "mahavira",    "margulis",    "matsumoto",    "maxwell",    "mayer",    "mccarthy",    "mcclintock",    "mclaren",    "mclean",    "mcnulty",    "mendel",    "mendeleev",    "meitner",    "meninsky",    "merkle",    "mestorf",    "mirzakhani",    "montalcini",    "moore",    "morse",    "murdock",    "moser",    "napier",    "nash",    "neumann",    "newton",    "nightingale",    "nobel",    "noether",    "northcutt",    "noyce",    "panini",    "pare",    "pascal",    "pasteur",    "payne",    "perlman",    "pike",    "poincare",    "poitras",    "proskuriakova",    "ptolemy",    "raman",    "ramanujan",    "ride",    "ritchie",    "rhodes",    "robinson",    "roentgen",    "rosalind",    "rubin",    "saha",    "sammet",    "sanderson",    "satoshi",    "shamir",    "shannon",    "shaw",    "shirley",    "shockley",    "shtern",    "sinoussi",    "snyder",    "solomon",    "spence",    "stonebraker",    "sutherland",    "swanson",    "swartz",    "swirles",    "taussig",    "tereshkova",    "tesla",    "tharp",    "thompson",    "torvalds",    "tu",    "turing",    "varahamihira",    "vaughan",    "visvesvaraya",    "volhard",    "wescoff",    "wilbur",    "wiles",    "williams",    "williamson",    "wilson",    "wing",    "wozniak",    "wright",    "wu",    "yalow",    "yonath",    "zhukovsky",
]

# Matches an unedited default template: "# Any Title\n*Created: YYYY-MM-DD HH:MM*"
DEFAULT_TEMPLATE_RE = re.compile(r"^# .+\n\*Created: \d{4}-\d{2}-\d{2} \d{2}:\d{2}\*$")


def generate_docker_name(target_dir: Path) -> str:
    """Generates a Docker-style 'adjective_surname' name, avoiding collisions."""
    while True:
        adj = random.choice(ADJECTIVES)
        surname = random.choice(SURNAMES)
        if adj == "boring" and surname == "wozniak":
            continue
        name = f"{adj}_{surname}"
        if not (target_dir / f"{name}.md").exists():
            return name


def is_note_empty(file_path: Path) -> bool:
    """Returns True if a note is blank, whitespace-only, or contains only the default header."""
    try:
        content = file_path.read_text(encoding="utf-8").strip()
    except OSError:
        return False

    if not content:
        return True

    return bool(DEFAULT_TEMPLATE_RE.match(content))


def prune_notes(target_dir: Path) -> None:
    """Finds empty or unmodified notes and deletes them."""
    if not target_dir.exists():
        print(f"Directory {target_dir} does not exist.")
        return

    empty_files = sorted(
        f for f in target_dir.glob("*.md") if f.is_file() and is_note_empty(f)
    )

    if not empty_files:
        print("No empty notes found to prune.")
        return

    print(f"Found {len(empty_files)} empty note(s) in {target_dir}:")
    deleted = 0
    for f in empty_files:
        print(f"  - Deleting {f.name}")
        try:
            f.unlink()
            deleted += 1
        except OSError as e:
            print(f"Failed to delete {f.name}: {e}", file=sys.stderr)

    print(f"Deleted {deleted} note(s).")


def main():
    parser = argparse.ArgumentParser(
        description="Create or open a markdown note."
    )
    parser.add_argument(
        "name",
        nargs="?",
        help="Optional name of the note (without .md extension)",
    )
    parser.add_argument(
        "-d",
        "--dir",
        type=Path,
        default=NOTES_DIR,
        help="Directory to store notes (default: ~/notes)",
    )
    parser.add_argument(
        "-p",
        "--prune",
        action="store_true",
        help="Find and delete empty or unedited notes (with confirmation)",
    )
    args = parser.parse_args()

    target_dir = args.dir.expanduser()

    if args.prune:
        prune_notes(target_dir)
        sys.exit(0)

    # Ensure notes directory exists
    target_dir.mkdir(parents=True, exist_ok=True)

    # Determine filename
    if args.name:
        clean_name = args.name.removesuffix(".md")
    else:
        clean_name = generate_docker_name(target_dir)

    file_path = target_dir / f"{clean_name}.md"

    # Pre-populate new files with a Markdown title and timestamp
    if not file_path.exists():
        title = clean_name.replace("_", " ").replace("-", " ").title()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        file_path.write_text(f"# {title}\n*Created: {timestamp}*\n\n\n", encoding="utf-8")

    # Open note
    try:
        subprocess.run(["nvim", "+", str(file_path)], check=True)
    except FileNotFoundError:
        print(
            "Error: 'nvim' editor not found. Please ensure it is installed and in your PATH.",
            file=sys.stderr,
        )
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)


if __name__ == "__main__":
    main()
