# -*- coding: utf-8 -*-
"""合并分片成品（幂等、无 BOM、纯 CRLF）。用法：python merge.py 成品.txt tmp/p1.txt tmp/s1.txt ..."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sbcore import RE_SHOT_NO, read_text  # noqa: E402


def merge_texts(parts):
    text = '\n\n'.join(p.strip('\n') for p in parts)
    text = text.replace('————————', '')
    text = re.sub(r'[ \t]+\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    chunks = text.split('📌【分镜')
    head = chunks[0].strip('\n')
    shots = ['📌【分镜' + c.strip('\n') for c in chunks[1:] if RE_SHOT_NO.match('📌【分镜' + c.strip('\n'))]
    if not shots:
        raise ValueError('分片里没有 📌【分镜 块，检查传入顺序。')
    return head + '\n\n' + ('\n\n————————\n\n'.join(shots)) + '\n'


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    out_path, parts = sys.argv[1], [read_text(p)[0] for p in sys.argv[2:]]
    text = merge_texts(parts)
    n_blocks, n_sep = text.count('📌【分镜'), text.count('————————')
    nums = [int(x) for x in RE_SHOT_NO.findall(text)]
    ok = '连续' if nums == list(range(1, len(nums) + 1)) else '异常：%s' % nums[:14]
    print('分镜块 %d／分隔线 %d（应 %d）／编号 %s' % (n_blocks, n_sep, n_blocks - 1, ok))
    data = text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    with open(out_path, 'wb') as f:
        f.write(data)
    print('写出 %s（%d 行／%d 字节／CRLF／无 BOM）' % (os.path.basename(out_path), text.count('\n'), len(data)))


if __name__ == '__main__':
    sys.exit(main())
