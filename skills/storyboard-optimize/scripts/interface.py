# -*- coding: utf-8 -*-
"""镜间接口与剧情连贯性自检（委托 sbcore.py）。用法：python interface.py 成品.txt [--within N]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import check_coherence, parse_out, read_text  # noqa: E402


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    within = int(sys.argv[sys.argv.index('--within') + 1]) if '--within' in sys.argv else 0
    res = check_coherence(parse_out(read_text(sys.argv[1])[0]), within)
    print('镜头 %d 个，接缝 %d 处' % (res['shots'], len(res['seams'])))
    for na, nb, ta, ea, hb, eb, flags in res['seams']:
        print('%s%2d→%-2d  %s ▸ %s ｜ %s ▸ %s' % ('⚠ ' if flags else '  ', na, nb, ta, ea, hb, eb))
        for f in flags:
            print('        · %s' % f)
    print('接口与连贯性疑点 %d 条%s' % (res['issues'], ('（界内 %d 镜）' % within) if within else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
