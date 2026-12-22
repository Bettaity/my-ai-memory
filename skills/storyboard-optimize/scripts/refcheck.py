# -*- coding: utf-8 -*-
"""refcheck.py — 反查 SKILL.md 与 references/ 里的章节引用是否悬空。用法：python refcheck.py [技能根目录]"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import read_text  # noqa: E402

CN = '零一二三四五六七八九'
RE_CH = re.compile(r'^## ([' + CN + r'十]+)、(.+)$')
RE_SEC = re.compile(r'^### (\d+)\.(\d+) (.+)$')
RE_RULE = re.compile(r'^(\d+)\. \*\*', re.M)
RE_STEP = re.compile(r'^(\d+)\. ')
REF_SEC = re.compile(r'(?:见|按|据|参|依|如|照|SKILL|（|\()[`\s]*([12]\d)\.(\d{1,2})(?![\d.])')
REF_CH = re.compile(r'`##\s*([' + CN + r'十]+)`')
REF_FLOW = re.compile(r'(?<![\d.])(\d{1,2})\s*(?:流程)?第\s*(\d+)\s*条')
REF_RULE = re.compile(r'硬规则\s*(\d+)')


def cn_to_int(s):
    if s == '十':
        return 10
    if s.startswith('十'):
        return 10 + CN.index(s[1])
    if s.endswith('十'):
        return CN.index(s[0]) * 10
    if '十' in s:
        a, b = s.split('十')
        return CN.index(a) * 10 + CN.index(b)
    return CN.index(s)


def scan_skill(text):
    chapters, sections, steps, cur = {}, set(), {}, None
    for line in text.split('\n'):
        m = RE_CH.match(line)
        if m:
            cur = cn_to_int(m.group(1)); chapters[cur] = m.group(2); steps.setdefault(cur, 0); continue
        m = RE_SEC.match(line)
        if m:
            sections.add((int(m.group(1)), int(m.group(2)))); continue
        if cur is not None:
            m = RE_STEP.match(line)
            if m and int(m.group(1)) == steps[cur] + 1:
                steps[cur] = int(m.group(1))
    rules = 0
    if '## 三、' in text:
        seg = text[text.index('## 三、'):]
        nxt = seg.find('\n## ', 1)
        nums = [int(x) for x in RE_RULE.findall(seg[:nxt] if nxt > 0 else seg)]
        rules = max(nums) if nums else 0
    return chapters, sections, steps, rules


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    skill_path = os.path.join(root, 'SKILL.md')
    if not os.path.exists(skill_path):
        print('找不到 SKILL.md：%s' % skill_path)
        return 2
    chapters, sections, steps, rules = scan_skill(read_text(skill_path)[0])
    ref_dir = os.path.join(root, 'references')
    files = [skill_path] + ([os.path.join(ref_dir, f) for f in sorted(os.listdir(ref_dir)) if f.endswith('.md')] if os.path.isdir(ref_dir) else [])
    bad, total = [], 0
    for path in files:
        rel = os.path.basename(path)
        for i, line in enumerate(read_text(path)[0].split('\n'), 1):
            snip = line.strip()[:88]
            for m in REF_CH.finditer(line):
                total += 1
                if cn_to_int(m.group(1)) not in chapters:
                    bad.append((rel, i, '章号', m.group(1), snip))
            for m in REF_SEC.finditer(line):
                tail = line[m.end():m.end() + 4].lstrip(' ')
                if tail[:1] in ('秒', 's', '字', '米', '元', '倍', '%') or tail[:2] in ('mm', '--'):
                    continue
                total += 1
                if (int(m.group(1)), int(m.group(2))) not in sections:
                    bad.append((rel, i, '节号', '%s.%s' % (m.group(1), m.group(2)), snip))
            for m in REF_FLOW.finditer(line):
                total += 1
                if steps.get(int(m.group(1)), 0) < int(m.group(2)):
                    bad.append((rel, i, '流程条', '%s/%s' % (m.group(1), m.group(2)), snip))
            for m in REF_RULE.finditer(line):
                total += 1
                if int(m.group(1)) > rules:
                    bad.append((rel, i, '硬规则', m.group(1), snip))
    print('章 %d ／小节 %d ／硬规则 %d 条\n扫描 %d 个文件、%d 处引用' % (len(chapters), len(sections), rules, len(files), total))
    if not bad:
        print('悬空引用 0 处，通过。')
        return 0
    print('悬空引用 %d 处：' % len(bad))
    for r in bad:
        print('  · %s 第 %d 行 [%s %s]  %s' % r)
    return 1


if __name__ == '__main__':
    sys.exit(main())
