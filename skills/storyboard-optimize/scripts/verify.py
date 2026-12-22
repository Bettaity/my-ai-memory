# -*- coding: utf-8 -*-
"""分镜稿自检（委托 sbcore.py）。用法：python verify.py [--merge] [--plot] [--head N] [源稿.txt] 成品.txt"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import (  # noqa: E402,F401
    CDECL, SCREEN_TXT, check_verify, dkey, parse_out, parse_src, read_text,
)

read = read_text  # 兼容外部脚本 import


def main():
    raw = sys.argv[1:]
    merge_m, plot_m, head_m, skip = '--merge' in raw, '--plot' in raw, None, set()
    for i, a in enumerate(raw):
        if a == '--head':
            if i + 1 >= len(raw):
                raise SystemExit('--head 后面要跟镜号，如 --head 2')
            head_m = int(raw[i + 1]); skip.add(i + 1)
        elif a.startswith('--head='):
            head_m = int(a.split('=', 1)[1])
    args = [a for i, a in enumerate(raw) if not a.startswith('--') and i not in skip]
    if not args:
        raise SystemExit(__doc__)
    out_path = args[-1]
    src_doc = parse_src(read_text(args[0])[0]) if len(args) > 1 else None
    text, meta = read_text(out_path)
    doc = parse_out(text)
    print('=' * 62)
    print('成品：%s' % os.path.basename(out_path))
    if not doc['blocks']:
        print('没有识别到 📌【分镜N】块 —— 这份稿不是参照物体例，先按 SKILL.md 回改再校验。')
        return 1
    err, warn, st = check_verify(doc, meta, src_doc, merge_m, plot_m, head_m)
    print('分镜 %d 个／分段 %d 个／总时长 %g 秒／台词 %d 句／人物卡 %d 张／背景卡 %d 张'
          % (st['blocks'], st['segs'], st['tot'], sum(st['got'].values()), st['cards'], st['bgs']))
    if st['appear']:
        print('出场分镜数：' + '、'.join('%s %d' % (k, v) for k, v in st['appear'].most_common()))
        small = [k for k, v in st['appear'].items() if v <= 2]
        if small:
            print('提示：以下 %d 张卡出场不超过两个分镜（按硬规则 11 换名不改性别）：%s' % (len(small), '、'.join(small)))
    if src_doc:
        if merge_m:
            print('合并稿：分段 %d 个，源稿镜头 %d 个，按每镜总时长比对' % (st['segs'], st['src_shots']))
        print('台词 源 %d 句／成品 %d 句' % (st['src_say'], sum(st['got'].values())))
    if warn:
        print('\n提醒 %d 条：' % len(warn))
        for w in warn[:20]:
            print('  · %s' % w)
    if err:
        print('\nERR %d 条：' % len(err))
        for e in err[:40]:
            print('  ✗ %s' % e)
        return 1
    print('\nERR 0 条，通过。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
