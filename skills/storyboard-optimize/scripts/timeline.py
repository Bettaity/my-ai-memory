# -*- coding: utf-8 -*-
"""台词时长核算（委托 sbcore.py）。用法：python timeline.py 成品.txt [--all] [--rate 5.8] [--mono 5.2] [--tol 0.5] [--cap 15]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import TL_DEFAULT, check_timeline, fmt_num, need_sec, parse_out, read_text  # noqa: E402,F401


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    show_all = '--all' in sys.argv
    opt = dict(TL_DEFAULT)
    for i, a in enumerate(sys.argv[1:]):
        if a in ('--rate', '--mono', '--tol', '--cap') and i + 2 < len(sys.argv):
            opt[a[2:]] = float(sys.argv[i + 2])
    if not args:
        raise SystemExit(__doc__)
    res = check_timeline(parse_out(read_text(args[0])[0]), opt)
    rows, shot_rows, heavy, over, tight, warn_dur, gaps = (
        res['rows'], res['shot_rows'], res['heavy'], res['over'], res['tight'], res['warn_dur'], res['gaps']
    )
    print('台词时长核算  %s' % os.path.basename(args[0]))
    print('口径：对白 %g 字/秒、独白 %g 字/秒；起口 %gs；换句 %gs、换人 %gs；逗号 %gs、省略号 %gs；容差 %gs；单镜上限 %gs\n'
          % (opt['rate'], opt['mono'], opt['lead'], opt['same'], opt['turn'], opt['pause'], opt['ellipsis'], opt['tol'], opt['cap']))
    if not rows:
        print('没有解析到分段。本脚本只认成品体例「📌【分镜X】＋时长：X秒＋【a-b秒】标签」。')
        return 2
    print('一、段长与台词需求（只列缺口 ≥ %gs 的段%s）' % (opt['tol'], '，--all 显示全部' if show_all else ''))
    print('  %-4s %-3s %-7s %-8s %-7s %s' % ('镜', '段', '段长', '台词需', '缺口', '判定'))
    shown = rows if show_all else heavy
    if not shown:
        print('  （无）每段都够念。')
    for no, k, L, nd, gap in shown:
        verdict = '加' if gap >= opt['tol'] else ('余量' if gap > 0 else '空')
        print('  %-4d %-3d %-7s %-8s %-7s %s' % (no, k, fmt_num(L), fmt_num(round(nd, 2)), '%+.2f' % gap, verdict))
    print('\n二、整镜是否装得下')
    for no, dur, *_ in over:
        print('  ⚠ 分镜%-3d %gs 超过 %gs 上限 —— 按 SKILL.md 十、第 12 条拆镜' % (no, dur, opt['cap']))
    if tight:
        print('  ✓ 顶格 %gs：分镜%s' % (opt['cap'], '、'.join(str(r[0]) for r in tight)))
    if not over:
        print('  ✓ 没有一镜超过 %gs' % opt['cap'])
    print('\n三、时长与段界')
    if warn_dur:
        for no, dur, s in warn_dur:
            print('  ⚠ 分镜%-3d 时长字段 %gs，各段相加 %gs，差 %+.2fs' % (no, dur, round(s, 2), round(s - dur, 2)))
    else:
        print('  ✓ 每镜各段相加等于「时长」字段')
    print('  %s 段界首尾相接' % ('⚠ 疑点：分镜' + '、'.join(map(str, gaps)) if gaps else '✓'))
    print('\n四、汇总：%d 镜 / %d 段 / %gs' % (len(shot_rows), sum(r[3] for r in shot_rows), round(sum(r[1] for r in shot_rows), 2)))
    if heavy:
        print('  需加长：%d 段，落在 %d 镜（%s），共需 +%gs' % (
            len(heavy), len(set(r[0] for r in heavy)),
            '、'.join(map(str, sorted(set(r[0] for r in heavy)))), round(sum(r[4] for r in heavy), 2)))
    else:
        print('  需加长：0 段')
    if over:
        print('  需拆镜：%d 镜（%s）' % (len(over), '、'.join(str(r[0]) for r in over)))
    return 1 if (heavy or over or warn_dur or gaps) else 0


if __name__ == '__main__':
    sys.exit(main())
