"""Print the inherited KX2 claims and their source links as Markdown."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = Path("../../../library")
PACK = LIB / "src/knowledge/candidate-packs/kx2"
PIN_HASH = "5bdbfa8e6bbf29ecfdb7a01290478ccf659dda358c91f734573a2237466d5845"
KINDS = {
    "narration": "叙述",
    "observed_case": "个案",
    "attributed_statement": "人物或文书说法",
    "character_assessment": "人物判断",
    "announced_plan": "提出的计划",
}


def read_pinned(name, digest):
    data = (HERE / PACK / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"{name} 与固定版本不一致")
    return json.loads(data)


def reference(span, speaker, count):
    start, end = span["lineStart"], span["lineEnd"]
    anchor = f"L{start}" if start == end else f"L{start}-L{end}"
    lines = str(start) if start == end else f"{start}–{end}"
    label = (f'卷 {span["volume"]} / 文件 {span["fileNumber"]} / '
             f'原题 {span["headingNumber"]} / 第 {lines} 行')
    repeats = f" ×{count}" if count > 1 else ""
    return f'[{label}]({LIB / span["path"]}#{anchor}){repeats} · {speaker}'


def main():
    pins = read_pinned("source-pins.json", PIN_HASH)["files"]
    batch = read_pinned("candidates.json", pins["candidates.json"])
    evidence = read_pinned("evidence.json", pins["evidence.json"])
    spans = {s["id"]: s for s in evidence["spans"]}
    names = {e["id"]: e["name"] for e in batch["entities"]}
    groups = defaultdict(list)
    for claim in batch["assertions"]:
        # Multiple index chunks can refer to the same passage within one claim.
        refs = Counter((r["evidenceId"], r["speaker"]) for r in claim["sources"])
        groups[claim["category"]].append((claim, refs))

    sources = [r for c in batch["assertions"] for r in c["sources"]]
    distinct = len({r["evidenceId"] for r in sources})
    links = sum(len(refs) for rows in groups.values() for _, refs in rows)
    print(f'# 旧库 {len(batch["assertions"])} 条候选判断与原文')
    print()
    print(f'[返回核对说明](README.md) · [旧候选]({PACK}/candidates.json) · '
          f'[证据表]({PACK}/evidence.json) · [批次校验值]({PACK}/source-pins.json) · '
          '[生成脚本](claims.py)')
    print()
    print(f'2026-12-29 快照，底本为本仓 [资料馆]({LIB}/README.md) `30d1bdc`。'
          f'《蛊真人》作者为蛊真人。Hansen233sb 在 Gu World `8757efe` 提交了'
          f'这批资料，见[迁入清单]({LIB}/manifest.csv)。'
          f'旧批次 `{batch["batchId"]}` 标注的提取工具为 `{batch["extractor"]}`。')
    print()
    print('**全部待人工复核。** 摘要、类型、条件、限制和说话人均沿用旧记录。'
          '点行号回看上下文，尤其留意人物判断与叙述、提出计划与实际发生的区别。')
    print()
    print(f'{len(sources)} 次引用涉及 {distinct} 个不同片段。'
          f'同一判断下，同一片段和说话人的重复引用合并显示，共 {links} 个原文链接。'
          '× 后的数字是索引分块引用次数，不代表独立证据数。')
    print()
    sections = sorted(groups.items(), key=lambda pair: -len(pair[1]))
    print(" · ".join(f"[{name}（{len(rows)}）](#{name})" for name, rows in sections))
    for name, rows in sections:
        print(f"\n## {name}\n")
        for claim, refs in rows:
            subject = names[claim["subject"]]
            conditions = "。".join(c.rstrip("。") for c in claim["conditions"])
            limits = "".join(claim["exceptions"])
            print(f'- **{subject}** · {KINDS[claim["claimKind"]]} · `{claim["id"]}`')
            print(f'  - {claim["value"]}')
            print(f'  - **条件**　{conditions}。**限制**　{limits}')
            for (key, speaker), count in refs.items():
                print("  -", reference(spans[key], speaker, count))


if __name__ == "__main__":
    main()
