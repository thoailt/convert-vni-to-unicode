import argparse
import os
import re
import zipfile
from pathlib import Path


# Bang chuyen ma VNI Windows -> Unicode.
# Thu tu thay the duoc giu co chu y: nhom 2 ky tu phai duoc xu ly truoc.
VNI_REPLACEMENTS = [
    ("\u00d4\u00d8", "\u1edc"),
    ("\u00d4\u00d9", "\u1eda"),
    ("\u00d4\u00db", "\u1ede"),
    ("\u00d4\u00d5", "\u1ee0"),
    ("\u00d4\u00cf", "\u1ee2"),
    ("\u00d6\u00d8", "\u1eea"),
    ("\u00d6\u00d9", "\u1ee8"),
    ("\u00d6\u00db", "\u1eec"),
    ("\u00d6\u00d5", "\u1eee"),
    ("\u00d6\u00cf", "\u1ef0"),
    ("\u00d1", "\u0110"),
    ("\u00d4", "\u01a0"),
    ("\u00d6", "\u01af"),
    ("A\u00c2", "\u00c2"),
    ("A\u00c0", "\u1ea6"),
    ("A\u00c1", "\u1ea4"),
    ("A\u00c5", "\u1ea8"),
    ("A\u00c3", "\u1eaa"),
    ("A\u00c4", "\u1eac"),
    ("A\u00ca", "\u0102"),
    ("A\u00c8", "\u1eb0"),
    ("A\u00c9", "\u1eae"),
    ("A\u00da", "\u1eb2"),
    ("A\u00dc", "\u1eb4"),
    ("A\u00cb", "\u1eb6"),
    ("A\u00d8", "\u00c0"),
    ("A\u00d9", "\u00c1"),
    ("A\u00db", "\u1ea2"),
    ("A\u00d5", "\u00c3"),
    ("A\u00cf", "\u1ea0"),
    ("E\u00c2", "\u00ca"),
    ("E\u00c0", "\u1ec0"),
    ("E\u00c1", "\u1ebe"),
    ("E\u00c5", "\u1ec2"),
    ("E\u00c3", "\u1ec4"),
    ("E\u00c4", "\u1ec6"),
    ("E\u00d8", "\u00c8"),
    ("E\u00d9", "\u00c9"),
    ("E\u00db", "\u1eba"),
    ("E\u00d5", "\u1ebc"),
    ("E\u00cf", "\u1eb8"),
    ("I\u00d8", "\u00cc"),
    ("I\u00d9", "\u00cd"),
    ("I\u00db", "\u1ec8"),
    ("I\u00d5", "\u0128"),
    ("I\u00cf", "\u1eca"),
    ("O\u00c2", "\u00d4"),
    ("O\u00c0", "\u1ed2"),
    ("O\u00c1", "\u1ed0"),
    ("O\u00c5", "\u1ed4"),
    ("O\u00c3", "\u1ed6"),
    ("O\u00c4", "\u1ed8"),
    ("O\u00d8", "\u00d2"),
    ("O\u00d9", "\u00d3"),
    ("O\u00db", "\u1ece"),
    ("O\u00d5", "\u00d5"),
    ("O\u00cf", "\u1ecc"),
    ("U\u00d8", "\u00d9"),
    ("U\u00d9", "\u00da"),
    ("U\u00db", "\u1ee6"),
    ("U\u00d5", "\u0168"),
    ("U\u00cf", "\u1ee4"),
    ("Y\u00d8", "\u1ef2"),
    ("Y\u00d9", "\u00dd"),
    ("Y\u00db", "\u1ef6"),
    ("Y\u00d5", "\u1ef8"),
    ("Y\u00cf", "\u1ef4"),
    ("\u00f4\u00f8", "\u1edd"),
    ("\u00f4\u00f9", "\u1edb"),
    ("\u00f4\u00fb", "\u1edf"),
    ("\u00f4\u00f5", "\u1ee1"),
    ("\u00f4\u00ef", "\u1ee3"),
    ("\u00f6\u00f8", "\u1eeb"),
    ("\u00f6\u00f9", "\u1ee9"),
    ("\u00f6\u00fb", "\u1eed"),
    ("\u00f6\u00f5", "\u1eef"),
    ("\u00f6\u00ef", "\u1ef1"),
    ("\u00f1", "\u0111"),
    ("\u00f4", "\u01a1"),
    ("\u00f6", "\u01b0"),
    ("a\u00e2", "\u00e2"),
    ("a\u00e0", "\u1ea7"),
    ("a\u00e1", "\u1ea5"),
    ("a\u00e5", "\u1ea9"),
    ("a\u00e3", "\u1eab"),
    ("a\u00e4", "\u1ead"),
    ("a\u00ea", "\u0103"),
    ("a\u00e8", "\u1eb1"),
    ("a\u00e9", "\u1eaf"),
    ("a\u00fa", "\u1eb3"),
    ("a\u00fc", "\u1eb5"),
    ("a\u00eb", "\u1eb7"),
    ("a\u00f8", "\u00e0"),
    ("a\u00f9", "\u00e1"),
    ("a\u00fb", "\u1ea3"),
    ("a\u00f5", "\u00e3"),
    ("a\u00ef", "\u1ea1"),
    ("e\u00e2", "\u00ea"),
    ("e\u00e0", "\u1ec1"),
    ("e\u00e1", "\u1ebf"),
    ("e\u00e5", "\u1ec3"),
    ("e\u00e3", "\u1ec5"),
    ("e\u00e4", "\u1ec7"),
    ("e\u00f8", "\u00e8"),
    ("e\u00f9", "\u00e9"),
    ("e\u00fb", "\u1ebb"),
    ("e\u00f5", "\u1ebd"),
    ("e\u00ef", "\u1eb9"),
    ("i\u00f8", "\u00ec"),
    ("i\u00f9", "\u00ed"),
    ("i\u00fb", "\u1ec9"),
    ("i\u00f5", "\u0129"),
    ("i\u00ef", "\u1ecb"),
    ("o\u00e2", "\u00f4"),
    ("o\u00e0", "\u1ed3"),
    ("o\u00e1", "\u1ed1"),
    ("o\u00e5", "\u1ed5"),
    ("o\u00e3", "\u1ed7"),
    ("o\u00e4", "\u1ed9"),
    ("o\u00f8", "\u00f2"),
    ("o\u00f9", "\u00f3"),
    ("o\u00fb", "\u1ecf"),
    ("o\u00f5", "\u00f5"),
    ("o\u00ef", "\u1ecd"),
    ("u\u00f8", "\u00f9"),
    ("u\u00f9", "\u00fa"),
    ("u\u00fb", "\u1ee7"),
    ("u\u00f5", "\u0169"),
    ("u\u00ef", "\u1ee5"),
    ("y\u00f8", "\u1ef3"),
    ("y\u00f9", "\u00fd"),
    ("y\u00fb", "\u1ef7"),
    ("y\u00f5", "\u1ef9"),
    ("y\u00ef", "\u1ef5"),
]


# Cac truong hop con sot trong slide thuc te.
# VNI Windows co mot vai ky tu don le mo ho, nen nhung rule nay duoc them de
# giai quyet cac cum tu thuong gap sau khi da chuyen bang bang chinh.
POST_REPLACEMENTS = [
    ("Ngh\u00f3a", "Ngh\u0129a"),
    ("ngh\u00f3a", "ngh\u0129a"),
    ("\u00e6", "\u1ec9"),
    ("\u1ede\u00fb", "\u1ede"),
    ("\u1edf\u00fb", "\u1edf"),
    ("b\u00f2", "b\u1ecb"),
    ("V\u00f2", "V\u1ecb"),
    ("v\u00f2", "v\u1ecb"),
    ("Nh\u00f2", "Nh\u1ecb"),
    ("nh\u00f2", "nh\u1ecb"),
    ("Ngh\u00f2", "Ngh\u1ecb"),
    ("ngh\u00f2", "ngh\u1ecb"),
    ("\u0110\u00f2a", "\u0110\u1ecba"),
    ("\u0111\u00f2a", "\u0111\u1ecba"),
    ("\u0110\u00f2nh", "\u0110\u1ecbnh"),
    ("\u0111\u00f2nh", "\u0111\u1ecbnh"),
]


TEXT_TAG_RE = re.compile(r"(<a:t>)(.*?)(</a:t>)", re.DOTALL)


def convert_vni_text(text: str) -> str:
    converted = text
    placeholders = []

    # Dung placeholder de tranh viec ket qua vua thay lai bi thay lan nua.
    for index, (source, target) in enumerate(VNI_REPLACEMENTS):
        token = f"\x00VNI{index}\x00"
        converted = converted.replace(source, token)
        placeholders.append((token, target))

    for token, target in placeholders:
        converted = converted.replace(token, target)

    for source, target in POST_REPLACEMENTS:
        converted = converted.replace(source, target)

    return converted


def convert_xml_text(xml_text: str) -> str:
    def replace_text(match: re.Match[str]) -> str:
        start, text, end = match.groups()
        return f"{start}{convert_vni_text(text)}{end}"

    return TEXT_TAG_RE.sub(replace_text, xml_text)


def convert_pptx_file(input_path: Path, output_path: Path) -> int:
    converted_entries = 0

    with zipfile.ZipFile(input_path, "r") as src:
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as dst:
            for info in src.infolist():
                data = src.read(info.filename)

                if info.filename.startswith("ppt/") and info.filename.endswith(".xml"):
                    xml_text = data.decode("utf-8")
                    new_xml_text = convert_xml_text(xml_text)
                    if new_xml_text != xml_text:
                        converted_entries += 1
                    data = new_xml_text.encode("utf-8")

                dst.writestr(info, data)

    return converted_entries


def build_output_path(input_path: Path) -> Path:
    return input_path.with_name(f"{input_path.stem}_unicode{input_path.suffix}")


def iter_pptx_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]

    return sorted(item for item in path.rglob("*.pptx") if item.is_file())


def convert_path(path: Path, overwrite: bool) -> list[tuple[Path, Path, int]]:
    results = []

    for input_file in iter_pptx_files(path):
        output_file = input_file if overwrite else build_output_path(input_file)
        converted_entries = convert_pptx_file(input_file, output_file)
        results.append((input_file, output_file, converted_entries))

    return results


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Chuyen noi dung slide PPTX tu ma VNI Windows sang Unicode."
    )
    parser.add_argument(
        "path",
        help="Duong dan toi file .pptx hoac thu muc chua nhieu file .pptx",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Ghi de file goc thay vi tao file moi co hau to _unicode",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    target_path = Path(os.path.abspath(args.path))

    if not target_path.exists():
        raise SystemExit(f"Khong tim thay: {target_path}")

    results = convert_path(target_path, overwrite=args.overwrite)

    if not results:
        raise SystemExit("Khong tim thay file .pptx nao de xu ly.")

    for input_file, output_file, converted_entries in results:
        print(f"Input : {input_file}")
        print(f"Output: {output_file}")
        print(f"XML da doi: {converted_entries}")
        print()


if __name__ == "__main__":
    main()
