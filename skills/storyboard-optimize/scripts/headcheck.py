# -*- coding: utf-8 -*-
"""改开头版专用校验（委托 sbcore.py）。用法：python headcheck.py 源稿.txt 成品.txt --within 3"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import check_headcheck, parse_out, parse_src, read_text  # noqa: E402


def main():
    args = list(sys.argv[1:])
    within = None
    if '--within' in args:
        k = args.index('--within')
        within = int(args[k + 1]); del args[k:k + 2]
    if len(args) < 2:
        raise SystemExit(__doc__)
    src_doc = parse_src(read_text(args[0])[0])
    out_doc = parse_out(read_text(args[1])[0])
    res = check_headcheck(out_doc, src_doc, within)
    print('=' * 62)
    print('成品：%s' % os.path.basename(args[1]))
    print('分镜 %d 个／检查界：前 %d 镜可动，第 %d 镜起必须与原稿一致' % (res['n'], res['within'], res['within'] + 1))
    if not res['bad']:
        print('逐镜一致，界外零差异。')
    for i, tag, dly, dur, sd, od, sc, gc in res['bad']:
        print('—' * 62)
        print('分镜%d［%s］%s%s' % (i, tag, '台词不一致 ' if dly else '', '时长 %.2f→%.2f' % (sd or 0, od) if dur else ''))
        if dly:
            miss, extra = sc - gc, gc - sc
            print('  源 %d 句／成品 %d 句' % (sum(sc.values()), sum(gc.values())))
            if miss:
                print('  少：%s' % '／'.join(list(miss)[:5]))
            if extra:
                print('  多：%s' % '／'.join(list(extra)[:5]))
    print('=' * 62)
    if res['over']:
        print('界外有 %d 镜对不上：%s —— 不合规，回到源稿照抄。' % (len(res['over']), res['over']))
        return 1
    print('通过：差异只落在前 %d 镜，第 %d 镜起与源稿逐镜一致。' % (res['within'], res['within'] + 1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
