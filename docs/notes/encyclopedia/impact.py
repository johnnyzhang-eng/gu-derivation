"""按同一截止章对照撤回前后，列出退出和改用其他依据的判断。"""

import argparse
import json
import subprocess

import build


def _evidence(packet):
    return {
        claim["id"]: {"refs": claim["refs"], "parents": claim["parents"]}
        for entry in packet["entries"] for claim in entry["claims"]
    }


def report(catalog, through=None, withdrawn=(), withdrawn_lines=()):
    """只比较当前可见的证明路径，不改变原始判断、复核状态或默认答案。"""
    baseline = _evidence(build.select(catalog, through))
    packet = build.select(catalog, through, withdrawn, withdrawn_lines)
    current = _evidence(packet)
    removed = []
    changed = []
    for cid, evidence in baseline.items():
        if cid not in current:
            removed.append(cid)
        elif evidence != current[cid]:
            changed.append({"id": cid, "before": evidence, "after": current[cid]})
    return dict(edition=packet["edition"], note_hashes=packet["note_hashes"],
                through=through, withdrawn=packet["withdrawn"],
                withdrawn_lines=packet["withdrawn_lines"], before=len(baseline),
                after=len(current), removed=removed, changed=changed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", metavar="卷-文件", help="两次查阅使用相同截止章，默认查到全书末尾")
    parser.add_argument("--withdraw", action="append", default=[], help="撤回判断编号，可重复")
    parser.add_argument("--withdraw-lines", action="append", default=[], metavar="卷.文件.首行[-末行]",
                        help="撤回与指定行相交的完整引文，可重复")
    args = parser.parse_args()
    if not (args.withdraw or args.withdraw_lines):
        parser.error("请用 --withdraw 或 --withdraw-lines 指定撤回范围")
    try:
        through = tuple(map(int, args.through.split("-"))) if args.through is not None else None
        catalog = build.materials(build.NOTES.read_text(encoding="utf-8"), all_notes=True)
        result = report(catalog, through, args.withdraw, args.withdraw_lines)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
