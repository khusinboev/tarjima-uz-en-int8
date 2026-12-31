"""Command line interface for the offline Uzbek–English model."""
import argparse
import hashlib
import sys
from pathlib import Path

from fast_translation import LANGS, load

ROOT = Path(__file__).resolve().parent


def check_files():
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ", 1)
        digest = hashlib.sha256()
        with (ROOT / name).open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(f"SHA-256 mos kelmadi: {name}")
        print(f"OK  {name}")


def main():
    parser = argparse.ArgumentParser(description="O‘zbekcha ↔ inglizcha matn tarjimasi")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--source", choices=LANGS, help="Matnning asl tili")
    action.add_argument("--check", action="store_true", help="Model fayllarini tekshirish")
    parser.add_argument("text", nargs="?", help="Tarjima qilinadigan matn")
    args = parser.parse_args()
    if args.check and args.text is not None:
        parser.error("--check uchun matn kerak emas.")
    if args.source and not (args.text or "").strip():
        parser.error("Tarjima qilinadigan matnni kiriting.")

    weights = ROOT / "translation_latin" / "model.bin"
    if not weights.is_file() or weights.stat().st_size < 1024:
        parser.error("Model yuklanmagan. Repo papkasida git lfs pull buyrug‘ini bajaring.")
    try:
        if args.check:
            check_files()
        else:
            translate = load()
            print(translate(args.text.strip(), source=args.source))
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
