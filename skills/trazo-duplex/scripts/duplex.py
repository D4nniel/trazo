"""Check two scan stacks first. Write only a new, explicitly requested PDF."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import replay
except ImportError:
    sys.exit("Missing PDF dependencies. Review scripts/requirements.txt.")


class Stop(Exception):
    """A fixed reason that never contains file names or document text."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop("invalid_arguments")


def local(raw, suffix):
    path = Path(raw)
    if (path.suffix.lower() != suffix or str(path).startswith(("//", "\\\\"))
            or ":" in str(path)[len(path.drive):]):
        raise Stop("local_path_required")
    return path


def pages(path):
    if not path.is_file() or not 0 < path.stat().st_size <= replay.MAX_BYTES:
        raise Stop("input_missing_or_over_limit")
    doc = replay.read_pdf(path.read_bytes())
    if any(key in doc.root_object for key in ("/AcroForm", "/Perms")):
        raise Stop("use_plain_scans")
    return len(doc.pages)


def plan(args):
    if not args.fronts or not args.backs:
        raise Stop("two_inputs_required")
    first, second = (local(s, ".pdf") for s in (args.fronts, args.backs))
    counts = [pages(first), pages(second)]
    if first.samefile(second):
        raise Stop("same_input")
    if counts[0] != counts[1]:
        raise Stop("unequal_stacks")
    if sum(counts) > replay.MAX_PAGES:
        raise Stop("over_250_pages")
    if args.layout is not None:
        if args.order or args.turn_backs is not None or args.turn_fronts is not None:
            raise Stop("conflicting_options")
        rule = replay.read_layout(local(args.layout, ".json"))
        if not isinstance(rule, dict) or rule.get("mode") not in ("direct", "reverse"):
            raise Stop("duplex_template_required")
    else:
        if args.out is not None and not args.order:
            raise Stop("order_required")
        rule = dict(schema="trazo-pdf/1", mode=args.order,
                    turns=[args.turn_fronts or 0, args.turn_backs or 0])
    report = dict(sheets=counts[0], pages=sum(counts), clockwise=rule.get("turns"),
                  order=rule.get("mode"), examples={})
    for mode in ([rule["mode"]] if rule["mode"] else ["direct", "reverse"]):
        mapping = replay.layout_order(dict(rule, mode=mode), counts)
        selected = sorted(set([0, min(1, counts[0]-1), counts[0]-1]))
        report["examples"][mode] = [[mapping[2*i][1]+1, mapping[2*i+1][1]+1] for i in selected]
    if args.out is None:
        return dict(status="preview", **report)
    output = local(args.out, ".pdf")
    result = replay.replay(first, second, output, layout=rule)
    return dict(status="written", checked=len(result["pages"]), **report)


def sample(numbers):
    """A different sheet width and mark for each synthetic page, without text."""
    from pypdf.generic import DecodedStreamObject, NameObject
    doc = replay.PdfWriter()
    for n in numbers:
        page = doc.add_blank_page(width=180+n, height=260)
        mark = DecodedStreamObject()
        mark.set_data(f"0 0 0 rg 10 20 {12*n} 24 re f".encode("ascii"))
        page[NameObject("/Contents")] = doc._add_object(mark)
    out = BytesIO()
    doc.write(out)
    return out.getvalue()


def self_test():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        front, back, out = [root / s for s in ("front.pdf", "back.pdf", "copy.pdf")]
        front.write_bytes(sample([1, 3, 5]))
        back.write_bytes(sample([6, 4, 2]))
        args = argparse.Namespace(fronts=front, backs=back, out=None, layout=None,
                                  order=None, turn_backs=None, turn_fronts=None)
        check = plan(args)
        if check["examples"]["reverse"] != [[1, 3], [2, 2], [3, 1]] or out.exists():
            raise Stop("preview_failed")
        args.out, args.order = out, "reverse"
        plan(args)
        raw = out.read_bytes()
        widths = [int(p.mediabox.width)-180 for p in replay.read_pdf(raw).pages]
        if widths != [1, 2, 3, 4, 5, 6]:
            raise Stop("wrong_order")
        try:
            plan(args)
        except FileExistsError:
            if out.read_bytes() != raw:
                raise Stop("copy_changed")
        else:
            raise Stop("overwrite_guard_failed")
        back.write_bytes(sample([6, 2]))
        args.out = root/"incomplete.pdf"
        try:
            plan(args)
        except Stop as err:
            if str(err) != "unequal_stacks" or args.out.exists():
                raise Stop("missing_page_guard_failed") from None
        else:
            raise Stop("missing_page_guard_failed")
    return dict(status="self_test_passed", sequence=widths, overwrite="blocked", missing_side="blocked")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("fronts", nargs="?")
    parser.add_argument("backs", nargs="?")
    parser.add_argument("--self-test", action="store_true", help="Use temporary synthetic scans only")
    parser.add_argument("--order", choices=["direct", "reverse"], help="How to read the backs stack")
    parser.add_argument("--layout", help="Reviewed Trazo duplex JSON rule")
    parser.add_argument("--out", help="New PDF path. Omit to preview counts and pairings")
    for side in ("fronts", "backs"):
        parser.add_argument("--turn-"+side, type=int, choices=(0, 90, 180, 270),
                            help="Additional clockwise rotation")
    try:
        args = parser.parse_args()
        if args.self_test:
            if len(sys.argv) != 2:
                raise Stop("self_test_takes_no_files")
            result = self_test()
        else:
            result = plan(args)
        print(json.dumps(result, separators=(",", ":")))
        return 0
    except Stop as exc:
        reason = str(exc)
    except FileExistsError:
        reason = "destination_exists"
    except Exception:
        reason = "check_files_rule_or_permissions"
    print(json.dumps(dict(status="stopped", reason=reason)), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
