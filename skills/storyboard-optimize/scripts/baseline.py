# -*- coding: utf-8 -*-
"""量源稿基线（复用 sbcore.py）。用法：python baseline.py 源稿.txt"""
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import dkey, parse_src, read_text  # noqa: E402


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    path = sys.argv[1]
    text, _ = read_text(path)
    src = parse_src(text)
    shots, stated = src['shots'], src['stated']
    print('=' * 62)
    print('源稿：%s\n字符 %d／行 %d' % (os.path.basename(path), len(text), text.count('\n') + 1))
    if shots:
        tot = sum(x[0] for shs in shots.values() for x in shs)
        n = sum(len(shs) for shs in shots.values())
        label = 'Seedance 体例' if src['mode'] == 'seedance' else '七字段体例'
        print('\n【%s】分镜 %d 个／段 %d 个／总时长 %g 秒' % (label, len(shots), n, round(tot, 1)))
        if stated:
            sd = round(sum(stated.values()), 1)
            diff = '' if abs(sd - tot) < 1e-6 else '（差 %g 秒，以镜头为准）' % round(tot - sd, 1)
            print('标称总时长相加 %g 秒%s' % (sd, diff))
        for k in sorted(shots):
            v = [x[0] for x in shots[k]]
            print('  %02d: %d | %s | %g' % (k, len(v), '|'.join('%g' % x for x in v), round(sum(v), 2)))
        avg = tot / len(shots)
        if avg < 6 or len(shots) > tot / 10:
            print('\n⚠ 层级可疑：%d 个分镜共 %g 秒，均长 %.1f 秒（分镜应为 12—15 秒层）。' % (len(shots), round(tot, 1), avg))
    else:
        print('\n没识别到视频编号或分镜块，确认文件是否完整。')
    d = Counter(dkey(q) for shs in shots.values() for sh in shs for q in sh[2])
    print('\n台词 %d 句（去重后 %d 种）' % (sum(d.values()), len(d)))
    sc_lines = [l for l in text.split('\n') if '屏幕字' in l]
    print('屏幕字行 %d／旁注 %d／灯光方案 %d／半角括号 %d／直引号 %d' % (
        len(sc_lines), len(re.findall(r'旁注（', text)), len(re.findall(r'【?灯光方案】?', text)),
        text.count('(') + text.count(')'), text.count('"')))


if __name__ == '__main__':
    sys.exit(main())
