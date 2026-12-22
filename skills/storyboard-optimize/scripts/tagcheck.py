# -*- coding: utf-8 -*-
"""段级校对（委托 sbcore.py）。用法：python tagcheck.py [--plot] [--head N] 源稿.txt 成品.txt"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import check_tagcheck, parse_out, parse_src, read_text  # noqa: E402


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    plot = '--plot' in sys.argv
    head, skip = 0, set()
    for i, a in enumerate(sys.argv):
        if a == '--head' and i + 1 < len(sys.argv):
            head = int(sys.argv[i + 1]); skip.add(i + 1)
    files = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and i not in skip]
    src_doc = parse_src(read_text(files[0])[0])
    out_doc = parse_out(read_text(files[1])[0])
    err, warn = check_tagcheck(out_doc, src_doc, plot=plot, head=head)
    nshot = sum(len(v) for v in src_doc['shots'].values())
    nseg = sum(len(b['segs']) for b in out_doc['blocks'])
    print('分镜 %d 个／分段 %d 个／源稿镜头 %d 个' % (len(out_doc['blocks']), nseg, nshot))
    print('段数分布 %s' % dict(Counter(len(b['segs']) for b in out_doc['blocks'])))
    for name, key in (('切分与段长', 'cut'), ('起手标签', 'tag'), ('整镜台词', 'say'), ('时长', 'dur')):
        if err[key]:
            print('%s异常 %d' % (name, len(err[key])))
            for no, msg in err[key]:
                print('    分镜%d  %s' % (no, msg))
    print('段级台词归属偏差 %d（只提示，不判错%s）' % (len(warn), '；前 8 条' if len(warn) > 8 else ''))
    for no, msg in warn[:8]:
        print('    分镜%d  %s' % (no, msg))
    ok = not any(err.values())
    print('通过。' if ok else '不通过，逐条改完再跑。')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
