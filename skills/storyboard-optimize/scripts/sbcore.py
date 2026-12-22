# -*- coding: utf-8 -*-
"""storyboard-optimize 高速统一内核：单次解析、预编译正则、全部校验共用。"""
import os, re, sys
from collections import Counter

SHOT = {'远景', '全景', '中景', '中近景', '近景', '特写'}
SHOT_ORD = ('中近景', '远景', '全景', '中景', '近景', '特写')
ANGLE = ('平视', '微仰', '仰拍', '俯拍', '过肩', '侧背', '主观', '鸟瞰')
DEVICE = ('滑轨', '稳定器', '摇臂', '无人机', '轨道车', '斯坦尼康')
FIELDS = ('时长：', '分镜人物：', '分镜背景：', '一句话说清内容：', '光影描述：')
CDECL = (
    '画面质感：极致电影级质感，加一个柔光片，8K超高清，微颗粒感，非完美锐度，轻微色差，暗部细节保留，高动态范围',
    '禁止项：文字/UI/水印/Log0/角标/可读文字/真实UI现实夸张，禁止无反作用力动作。',
    '强制声明：无背景音乐，仅保留环境音与人声，画面禁字幕/文字/水印/logo，禁止可读文字。动作连贯流畅，空间方位恒定不漂移。',
)
CDECL_ALIEN = (
    '画面质感：极致电影级质感，加一个柔光片，8K超高清，微颗粒感，非完美锐度，轻微色差，暗部细节保留，高动态范围',
    '禁止项：文字/UI/水印/Log0/角标/可读文字/真实UI现实夸张，禁止无反作用力动作。',
    '强制声明：无背景音乐，仅保留环境音与人声，画面禁字幕/文字/水印/logo，禁止可读文字。',
)
CDECL_ALL = (CDECL, CDECL_ALIEN)
BANNED = ('画面', '镜头', '运镜', '占画面', '其他', '竖屏', '竖幅', '9:16', '竖构图')
SYMBOLS = ('**', '|', '(', ')', '"', '“', '”')
TAIL_PUNCT = '。！？…，、；,.;!? '
ENTER_W = ('走进', '走进来', '推门', '来到', '迈进来', '跨进来')
PROPS_W = ('合同', '公文包', '瓶盖', '空杯', '酒杯', '杯子', '酒瓶', '印泥', '烟灰缸', '烟', '手机', '笔', '文件', '茶', '刀', '秤', '筐')
DAY_W = ('清晨', '早上', '上午', '中午', '午后', '白天', '日光', '天亮')
NIGHT_W = ('夜晚', '深夜', '半夜', '当晚', '傍晚', '夜色', '黑夜')
TIME_CUE = ('次日', '第二天', '当晚', '傍晚', '清晨', '几天后', '几个月后', '两天后', '三天后', '半个月后', '转眼', '小时后', '夜里', '明早')
TL_DEFAULT = {'rate': 5.8, 'mono': 5.2, 'lead': 0.2, 'same': 0.15, 'turn': 0.35, 'pause': 0.08, 'ellipsis': 0.2, 'tol': 0.5, 'cap': 15.0}

RE_NEWLAB = re.compile(r'^景别[·・]机位[：:]\s*(.+)$')
RE_RATIO = re.compile(r'光比\s*[:：]?\s*[\d.]')
RE_PRONOUN = re.compile(r'(?<![其同])[他她它]')
RE_REL_POS = re.compile(
    r'延续分镜\s*\d*|延续上[一]?[镜段]|延续[^，。；\n]{0,20}(?:站位|方位|坐位|位置|布局|格局)'
    r'|承接上[一]?[镜段]|承接分镜\s*\d*|承接[^，。；\n]{0,24}(?:站位|方位|坐位|位置|布局|格局|内外|长桌|办公桌|大班台|流水线|补光灯下)'
    r'|(?:站位|方位|坐位|位置|布局|格局)(?:不变|恒定|照旧|依旧|保持不变|承接|延续)'
    r'|同一(?:餐桌|大堂|办公室|车间|直播台|发货广场|房间|客厅|餐厅|场景|场地|位置|地点|桌旁|桌前|街头|街道|院子|仓库|果园|田埂|地头|山坡|货架|柜台|大厅|会议室|厂房|工位|厨房|门店|展柜|展厅)'
    r'|同上[镜段]?(?:站位|方位|位置|坐位)'
)
RE_SEC4 = re.compile(r'^四、\s*分镜正文.*$', re.M)
RE_SEC5 = re.compile(r'^五、\s*改动说明.*$', re.M)
RE_PEOPLE_SEC = re.compile(r'一、\s*人物(?:生成中文)?提示词.*?\n(.*?)(?=\n[一二三四五]、)', re.S)
RE_CARD_HDR = re.compile(r'\d+\.\s*([^\s：，。]{1,20})(?:：|$)')
RE_BG_DEF = re.compile(r'^背景([A-Z])\s', re.M)
RE_BG_REF = re.compile(r'(?:背景|^|、)([A-Z])(?=\s|$|、)')
RE_SHOT_NO = re.compile(r'📌【分镜\s*(\d+)】')
RE_DUR = re.compile(r'时长：([\d.]+)秒')
RE_SEG_FULL = re.compile(r'【([\d.]+)-([\d.]+)秒】([^。]+)。(.*)')
RE_SEG_TIME = re.compile(r'【([\d.]+)-([\d.]+)秒】')
RE_VID_NO = re.compile(r'视频编号\s*(\d+)(?:\s*（总时长\s*([\d.]+)\s*秒）)?')
RE_SRC_SHOT = re.compile(r'镜头\s*\d+\s*（([\d.]+)\s*秒）(.*)')
RE_QUOTE_ANY = re.compile(r'(?:「([^」]*)」|"([^"]*)")')
RE_QUOTE_CN = re.compile(r'「([^」]*)」')
RE_DKEY_STRIP = re.compile(r'[\u300e\u300f"\u201c\u201d\u2018\u2019\']')
RE_SAY_COLON = re.compile(r'：(?:「[^」]*」)+')
RE_MV_PREFIX = re.compile(r'^运镜：[^\n—]*——', re.M)
RE_MV_LINE = re.compile(r'(.{2,10})——(.+)$')
RE_FOCAL_MM = re.compile(r'景别锁定\d+mm')
RE_FOCAL_CUT = re.compile(r'[\d.]+\s*秒切')
RE_MM_OR_F = re.compile(r'\d+\s*mm|f\s*/')
RE_MOVE_VERB = re.compile(r'[推拉摇移跟升降甩]')
RE_DOT = re.compile(r'[·・•]')
RE_SPEED = re.compile(r'慢|轻缓|舒缓|缓|平稳|中速|快|极快|变速|静|定机|悬停')
RE_EXPR = re.compile(r'眉|眼皮|眼角|眼眶|瞳孔|眼神|鼻翼|鼻子|嘴角|嘴唇|唇|下颌|下巴|喉结|喉头|腮|牙|脸|呼吸|吞咽|喘|抿|皱眉|挑眉|眯|笑|哭|咬|瞪眼|瞪圆|红眼|眼红|哽咽|咽口水|抽泣|泪|愁眉|皱着')
RE_STILL = re.compile(r'原地|机位不动|机位不移动|机位不挪|机位停驻|机位稳住|稳稳定住|定机|固定机位|悬停|静定|静止|机位[^，。]{0,10}(?:定住|停住|稳住)')
RE_FAST = re.compile(r'极快|快速|疾推|急推|(?<![轻爽痛畅飞])快(?![步乐意捷])')
RE_SLOW_SPEECH = re.compile(r'一字一句|慢条斯理|缓缓开口|缓缓说出|缓缓道出|语重心长|娓娓道来')
RE_NUM_DOT = re.compile(r'(?<=\d)[,\.](?=\d)')
RE_HALFP = re.compile(r'[,\.!?;:]')
RE_CN_SUB = re.compile(r'^[一二三四五六七八九十]、', re.M)
RE_HAN = re.compile(r'[\u4e00-\u9fa5A-Za-z0-9]')
RE_ELLIP = re.compile(r'…+|\.{3,}')
RE_EMO = re.compile(r'情绪目的：(?:【([松紧爆收])】)?([^→\n]+)→([^→\n]+)')
RE_EMO_WAVE = re.compile(r'^【([^】]+)】(.*)$')
EMO_WAVES = {'松', '紧', '爆', '收'}
RE_IF_SAY = re.compile(r'([\u4e00-\u9fa5A-Za-z]{2,8})：「([^」]*)」')
RE_AMP = re.compile(
    r'(?P<a1>带过|带去|一样样|一件件|一个一个|一并带|一并收进|一并拉开|连着带|连成一条线|连成一排)'
    r'|(?P<a2>从[^，。]{2,10}那头)|(?P<a3>(?<!半)[一二两三四五六七八九十\d]+步)|(?P<a4>两三步|几步)'
    r'|(?P<a5>跟着[^，。]{0,8}[跑追]|机身跟[^，。]{0,8}[跑追])|(?P<a6>穿过|横穿|纵贯|绕场|全场)'
    r'|(?P<a7>整张|整条|整列|整排)|(?P<a8>环绕|环形|绕[^，。]{0,8}[转圈])'
)
AMP_WHY = {'a1': '跨多件实物', 'a2': '跨场地距离', 'a3': '整步位移', 'a4': '跟镜距离过大', 'a5': '跟拍跑追', 'a6': '横穿全场', 'a7': '跨越整件', 'a8': '环绕旋转'}
SCREEN_TXT = (
    re.compile(r'屏幕字（[^）]*）：[ \t]*(?:「[^」]*」[ \t]*[；;]?)+'),
    re.compile(r'屏幕字[：:]?[ \t]*(?:「[^」]*」[ \t]*[/／；;]?)+'),
    re.compile(r'(?:画面字|旁注)（[^）]*）：「[^」]*」?'),
    re.compile(r'(?:「[^」]*」[ \t]*)+（屏幕字[^）]*）[，。；,;]?'),
    re.compile(r'顶部小字「[^」]*」'),
    re.compile(r'「[^」]*」[ \t]*(?:为|是)场景实物字[^。）]*'),
    re.compile(r'画面(?:右上|左下|左上|右下|顶部|底部|左侧|右侧)?[^：:\n]{0,12}[：:]\s*"[^"]*"'),
    re.compile(r'（[^）]*?(?:人物卡|黄字注|黄字卡|屏幕字|旁注)[^）]*?[：:]\s*"[^"]*"[^）]*?）'),
)


def read_text(path):
    raw = open(path, 'rb').read()
    meta = {'bom': raw[:3] == b'\xef\xbb\xbf', 'crlf': raw.count(b'\r\n'), 'lf': raw.count(b'\n')}
    for enc in ('utf-8-sig', 'gbk'):
        try:
            return raw.decode(enc).replace('\r\n', '\n'), meta
        except UnicodeDecodeError:
            pass
    raise SystemExit('读不出编码：%s' % path)


def dkey(s): return RE_DKEY_STRIP.sub('', s).strip().rstrip(TAIL_PUNCT)
def fmt_num(x): return ('%.1f' % x).rstrip('0').rstrip('.')


def strip_screen(text):
    for pat in SCREEN_TXT:
        text = pat.sub('，', text)
    return text


def shot_of(label):
    lab = RE_DOT.sub('', RE_NEWLAB.sub(r'\1', label.strip()))
    return next((sh for sh in SHOT_ORD if lab.startswith(sh)), '')


def parse_out(text):
    m4 = RE_SEC4.search(text)
    body = text[m4.end():] if m4 else text
    m5 = RE_SEC5.search(body)
    body = body[:m5.start()] if m5 else body
    raw, clean_body = body, body.replace('————————', '\n')
    parts = [p for p in ('📌【分镜' + x for x in clean_body.split('📌【分镜')[1:] if x.strip()) if RE_SHOT_NO.match(p)]

    cards, mp = [], RE_PEOPLE_SEC.search(text)
    if mp:
        name, buf = None, []
        for ln in mp.group(1).split('\n'):
            mm = RE_CARD_HDR.match(ln.strip())
            if mm:
                if name: cards.append((name, '\n'.join(buf)))
                name, buf = mm.group(1), [ln]
            elif name: buf.append(ln)
        if name: cards.append((name, '\n'.join(buf)))
    i_bg, j_bg = text.find('二、背景'), text.find('三、道具')
    bgs = RE_BG_DEF.findall(text[i_bg:j_bg]) if i_bg >= 0 and j_bg > i_bg else []

    parsed = []
    for b in parts:
        lines = [x for x in b.split('\n') if x.strip()]
        no, md = int(RE_SHOT_NO.match(b).group(1)), RE_DUR.search(b)
        p_raw = next((l[5:].strip() for l in lines if l.startswith('分镜人物：')), '')
        bg_raw = next((l[5:].strip() for l in lines if l.startswith('分镜背景：')), '')
        sum_raw = next((l[8:].strip() for l in lines if l.startswith('一句话说清内容：')), '')
        light_raw = next((l[5:].strip() for l in lines if l.startswith('光影描述：')), '')
        people = [re.sub(r'（.*?）', '', x).strip() for x in p_raw.split('、') if x.strip() and x.strip() != '无人物']
        segs = []
        for idx_l, ln in enumerate(lines):
            if not ln.startswith('【'): continue
            ms = RE_SEG_FULL.match(ln)
            if ms: st, en, tag = float(ms.group(1)), float(ms.group(2)), ms.group(3).strip()
            else:
                mt = RE_SEG_TIME.match(ln)
                if not mt: continue
                st, en, tag = float(mt.group(1)), float(mt.group(2)), ln[mt.end():].split('。', 1)[0].strip()
            em = RE_EMO.search(lines[idx_l + 2]) if idx_l + 2 < len(lines) and lines[idx_l + 2].startswith('情绪目的：') else None
            segs.append({'idx': idx_l, 'line': ln, 'st': st, 'en': en, 'len': round(en - st, 3), 'tag': tag,
                         'new': bool(RE_NEWLAB.match(tag)), 'say': RE_QUOTE_CN.findall(ln) if '「' in ln else [],
                         'say_pairs': RE_IF_SAY.findall(ln) if '：「' in ln else [],
                         'wave': (em.group(1) or '') if em else '',
                         'emo': (em.group(2).strip(), em.group(3).strip()) if em else ('', '')})
        parsed.append({'no': no, 'dur': float(md.group(1)) if md else None, 'raw': b, 'lines': lines,
                       'people_raw': p_raw, 'people': people, 'bg_raw': bg_raw, 'bg_ids': set(RE_BG_REF.findall(bg_raw)),
                       'sum': sum_raw, 'light': light_raw, 'segs': segs})
    return {'text': text, 'raw': raw, 'body': clean_body, 'blocks': parsed, 'cards': cards, 'bgs': bgs}


def parse_src(text):
    body_pos = text.find('【分镜正文】')
    scan = text[body_pos:] if body_pos >= 0 else text
    shots, stated, cur, cur_shot = {}, {}, None, None
    for ln in scan.split('\n'):
        mv = RE_VID_NO.search(ln)
        if mv and (ln.strip().startswith('视频编号') or body_pos >= 0):
            cur = int(mv.group(1)); shots[cur] = []; cur_shot = None
            if mv.group(2): stated[cur] = float(mv.group(2))
            continue
        if cur is None: continue
        ms = RE_SRC_SHOT.match(ln.strip())
        if ms: cur_shot = [float(ms.group(1)), ms.group(2).strip(), []]; shots[cur].append(cur_shot)
        elif ln.startswith('声音/对白：') and cur_shot is not None:
            d = strip_screen(ln[6:]).split('环境音：')[0]
            cur_shot[2].extend((q[0] or q[1]).strip() for q in RE_QUOTE_ANY.findall(d) if (q[0] or q[1]).strip())
    if shots: return {'mode': 'seedance', 'shots': shots, 'stated': stated}
    cur = None
    for ln in text.split('\n'):
        m = RE_SHOT_NO.match(ln.strip())
        if m: cur = int(m.group(1)); shots[cur] = []; continue
        if cur is not None and ln.startswith('【'):
            ms = RE_SEG_FULL.match(ln)
            if ms: shots[cur].append([round(float(ms.group(2)) - float(ms.group(1)), 2), ms.group(3).strip(),
                                      [(q[0] or q[1]).strip() for q in RE_QUOTE_ANY.findall(ln) if (q[0] or q[1]).strip()]])
    return {'mode': 'seven', 'shots': shots, 'stated': stated}


def need_sec(line, opt=None):
    if '：「' not in line: return 0.0
    opt, total, prev, pos, found = opt or TL_DEFAULT, (opt or TL_DEFAULT)['lead'], None, 0, False
    while True:
        k = line.find('：「', pos)
        if k < 0: break
        end = line.find('」', k + 2)
        if end < 0: break
        found, head = True, line[max(pos, k - 16):k]
        for sep in ('。', '，', ' ', '」', '：', '！', '？'):
            p = head.rfind(sep)
            if p >= 0: head = head[p + 1:]
        spk, par = (head[:head.find('（')], head[head.find('（'):]) if ('（' in head and head.endswith('）')) else (head, '')
        txt = line[k + 2:end]
        rate = opt['mono'] if ('独白' in par or '旁白' in par) else opt['rate']
        total += len(RE_HAN.findall(txt)) / rate + (txt.count('，') + txt.count('、')) * opt['pause'] + len(RE_ELLIP.findall(txt)) * opt['ellipsis']
        if prev is not None: total += opt['turn'] if spk != prev else opt['same']
        prev, pos = spk, end + 1
    return total if found else 0.0


def check_verify(doc, meta, src_doc=None, merge_mode=False, plot_mode=False, head_mode=None):
    err, warn, blocks, text, body, raw = [], [], doc['blocks'], doc['text'], doc['body'], doc['raw']
    if not blocks:
        return ['没有识别到 📌【分镜N】块'], [], {'blocks': 0, 'segs': 0, 'tot': 0.0, 'got': Counter(), 'appear': Counter(), 'cards': 0, 'bgs': 0, 'src_shots': 0, 'src_say': 0}
    tot = seg_cnt = wide_shots = 0
    focal_cnt, long_solo, over_cast = Counter(), [], []
    for i, blk in enumerate(blocks, 1):
        b, blines, segs = blk['raw'], blk['lines'], blk['segs']
        if blk['no'] != i: err.append('第 %d 块编号不是 %d' % (i, i))
        if blk['dur'] is None: err.append('分镜%d 缺时长' % i); continue
        dur = blk['dur']; tot += dur; seg_cnt += len(segs)
        if not segs: err.append('分镜%d 没有时间分段' % i)
        else:
            if abs(segs[0]['st']) > 1e-6: err.append('分镜%d 起点是 %.1f 秒，应从 0 开始' % (i, segs[0]['st']))
            if abs(segs[-1]['en'] - dur) > 1e-6: err.append('分镜%d 末段到 %.1f 秒，时长写 %.1f' % (i, segs[-1]['en'], dur))
            for k in range(len(segs) - 1):
                if abs(segs[k]['en'] - segs[k + 1]['st']) > 1e-6: err.append('分镜%d 时段断档 %.1f→%.1f' % (i, segs[k]['en'], segs[k + 1]['st']))
        for f in FIELDS:
            if b.count(f) != 1: err.append('分镜%d 字段「%s」出现 %d 次' % (i, f, b.count(f)))

        mv_cnt = sum(1 for x in blines if x.startswith('运镜：'))
        new_form, na, no_people = mv_cnt > 0, 0, not blk['people']
        if new_form and mv_cnt != len(segs): err.append('分镜%d 运镜行 %d 条／分段 %d 个' % (i, mv_cnt, len(segs)))
        if any(x.startswith('焦距光圈：') for x in blines):
            for s in segs:
                k, ln, off = s['idx'], s['line'], 1
                if new_form:
                    if not (k + 1 < len(blines) and blines[k + 1].startswith('运镜：')): err.append('分镜%d 段「%s」缺运镜行' % (i, ln[:12])); continue
                    mm = RE_MV_LINE.match(blines[k + 1][3:])
                    if not mm: err.append('分镜%d 运镜行格式错：%s' % (i, blines[k + 1][3:29]))
                    else:
                        name, txt = mm.group(1), mm.group(2)
                        if not (15 <= len(txt) <= 70): warn.append('分镜%d 运镜提示词 %d 字（宜 15—70）' % (i, len(txt)))
                        for w in DEVICE:
                            if w in txt: err.append('分镜%d 运镜提示词出现设备名「%s」' % (i, w))
                        if not RE_SPEED.search(txt): warn.append('分镜%d 运镜没给速度档：%s' % (i, name))
                        if RE_MM_OR_F.search(txt): err.append('分镜%d 运镜行带了焦段光圈：%s' % (i, txt[:24]))
                    if not (k + 2 < len(blines) and blines[k + 2].startswith('情绪目的：')): err.append('分镜%d 缺情绪目的行' % i)
                    else:
                        em = blines[k + 2][5:].strip()
                        mw = RE_EMO_WAVE.match(em)
                        if mw:
                            if mw.group(1) not in EMO_WAVES:
                                err.append('分镜%d 情绪波形标「【%s】」不在【松/紧/爆/收】内' % (i, mw.group(1)))
                            em_core = mw.group(2).strip()
                        else:
                            em_core = em
                        if em_core.count('→') != 1: err.append('分镜%d 情绪目的要写「A→B」：%s' % (i, em[:20]))
                        else:
                            aa, bb = [x.strip() for x in em_core.split('→')]
                            if not aa or not bb: err.append('分镜%d 情绪目的有一头为空' % i)
                            elif len(aa) > 6 or len(bb) > 6: warn.append('分镜%d 情绪目的过长：%s' % (i, em[:20]))
                    off = 3
                if not (k + off < len(blines) and blines[k + off].startswith('焦距光圈：')): err.append('分镜%d 缺焦距光圈行' % i); continue
                p = blines[k + off]
                if p.startswith('焦距光圈：不适用'): na += 1; continue
                if not RE_FOCAL_MM.search(p): err.append('分镜%d 焦距光圈行没写焦段：%s' % (i, p[:26]))
                else:
                    m_mm = re.search(r'(\d+)\s*mm', p, re.I)
                    if m_mm: focal_cnt[int(m_mm.group(1))] += 1
                if RE_FOCAL_CUT.search(p): err.append('分镜%d 参数行还在切档：%s' % (i, p[:26]))
                if not (60 <= len(p) <= 130): warn.append('分镜%d 参数行 %d 字（宜 60—130）' % (i, len(p)))
                if new_form and not no_people and not any(w in ln for w in ('空镜', '产品静帧', '黑场', '纯黑')) and not any(w in blines[k + 1] for w in ('空镜', '余韵')):
                    if not RE_EXPR.search(ln.split('：「', 1)[0]): warn.append('分镜%d 段「%s」没写表情' % (i, ln[:14]))
                if (s['en'] - s['st']) > 7.0 and s['say']:
                    spks = set(m.group(1).strip() for m in re.finditer(r'([^\s。！？；，、：「」]+?)：「', ln))
                    if len(spks) == 1:
                        long_solo.append('分镜%d(%g秒)' % (i, round(s['en'] - s['st'], 1)))
                if s['say'] and s.get('wave') != '收':
                    m_slow = RE_SLOW_SPEECH.search(ln.split('：「', 1)[0])
                    if m_slow:
                        warn.append('分镜%d 段「%s」含拖慢语速词「%s」，易致 AI 念白过慢（硬规则 24）' % (i, ln[:14], m_slow.group(0)))

        real_n = len(segs) - na
        if real_n > 12: err.append('分镜%d 真参数 %d 段，超 12 段上限' % (i, real_n))
        elif real_n > 5 or (real_n >= 4 and dur / real_n < 2.2): warn.append('分镜%d 分段偏碎（%d 段／%g 秒）' % (i, real_n, dur))
        if b.count('\n音效：主音效：') != 1: err.append('分镜%d 音效行 %d 条' % (i, b.count('\n音效：主音效：')))
        core = blines[:-3] if (len(blines) >= 3 and tuple(blines[-3:]) in CDECL_ALL) else blines
        if core is blines: err.append('分镜%d 末尾三行固定声明缺失或被改写' % i)
        if not core or not core[-1].startswith('音效：主音效：'): err.append('分镜%d 音效行不在三行声明之前' % i)

        for s in segs:
            lab, mnew = s['tag'], RE_NEWLAB.match(s['tag'])
            if mnew:
                c = mnew.group(1).strip()
                if '·' not in c and '・' not in c: err.append('分镜%d 标签缺角度：%s' % (i, lab)); continue
                shot, ang = RE_DOT.split(c, maxsplit=1)
                if shot not in SHOT: err.append('分镜%d 景别「%s」不合规' % (i, shot))
                elif shot in ('全景', '远景'): wide_shots += 1
                if not any(ang.strip().startswith(x) for x in ANGLE): err.append('分镜%d 角度「%s」不在八种内' % (i, ang.strip()))
                if RE_MOVE_VERB.search(ang): err.append('分镜%d 标签出现运动词：%s' % (i, ang.strip()))
                if RE_MM_OR_F.search(c): err.append('分镜%d 标签带焦段光圈：%s' % (i, c))
            elif new_form: err.append('分镜%d 标签未写成「景别·机位：景别·角度」：%s' % (i, lab))
            elif '·' not in lab and '・' not in lab: err.append('分镜%d 标签未加中点：%s' % (i, lab))
            else:
                shot, mv_w = RE_DOT.split(lab, maxsplit=1)
                if shot not in SHOT: err.append('分镜%d 景别「%s」不合规' % (i, shot))
                if not mv_w.strip(): err.append('分镜%d 标签缺机位：%s' % (i, lab))
                if RE_MM_OR_F.search(lab): err.append('分镜%d 标签带焦段光圈：%s' % (i, lab))

        for label, val in (('分镜人物', blk['people_raw']), ('分镜背景', blk['bg_raw'])):
            if '（' in val or '(' in val: err.append('分镜%d %s 带括注：%s' % (i, label, val[:36]))
        named_people = [p for p in blk['people'] if '群像' not in p and '人群' not in p and '众人' not in p]
        if len(named_people) > 3:
            over_cast.append('分镜%d(%d人)' % (i, len(named_people)))
        if '｜' in blk['bg_raw'] or '需要的道具' in blk['bg_raw']: err.append('分镜背景栏混入旧字段')
        if blk['sum'] and len(blk['sum']) < 25: warn.append('分镜%d 概括句只有 %d 字' % (i, len(blk['sum'])))

    burst_run = 0
    for blk in blocks:
        for s in blk['segs']:
            if s.get('wave') == '爆':
                burst_run += 1
                if burst_run == 6:
                    warn.append('情绪波形连续 ≥6 段【爆】（至分镜%d），易视觉疲劳，宜穿插【松】【紧】或【收】留呼吸' % blk['no'])
            else:
                burst_run = 0

    if len(blocks) >= 5 and long_solo:
        warn.append('单人长段 >7 秒共 %d 段（%s），宜在 4—5 秒处反切对手反应或道具特写防 AI 漂移（硬规则 22）' % (len(long_solo), '、'.join(long_solo[:6])))
    if over_cast:
        warn.append('单镜具名人物 >3 人共 %d 镜（%s），易致 AI 空间错乱与串脸，宜请非核心配角出画外或降维为群像（硬规则 22）' % (len(over_cast), '、'.join(over_cast[:8])))
    if len(blocks) >= 10 and focal_cnt:
        tot_f = sum(focal_cnt.values())
        f50 = focal_cnt.get(50, 0)
        if f50 * 100 > tot_f * 55:
            warn.append('50mm 焦段占比 %d%%（%d/%d 段）超 55%% 上限，宜增配 24mm/35mm 广角与 85mm 特写打破平视扎堆（硬规则 23）' % (round(f50 * 100 / tot_f), f50, tot_f))
        f_wide = sum(v for mm_v, v in focal_cnt.items() if mm_v <= 35)
        if focal_cnt.get(24, 0) == 0 and (f_wide * 10 < tot_f or wide_shots >= 3):
            warn.append('全片 24mm 广角为 0 段（≤35mm 仅 %d/%d 段），宜在空间建立或大场面补广角镜（硬规则 23）' % (f_wide, tot_f))

    if raw.count('————————') != len(blocks) - 1: err.append('分隔线 %d 条，应为 %d 条' % (raw.count('————————'), len(blocks) - 1))
    if text.count('————————') > len(blocks) - 1: warn.append('卡片区多出 %d 条分隔线' % (text.count('————————') - (len(blocks) - 1)))

    body_nc = body
    for group in CDECL_ALL:
        for c in group: body_nc = body_nc.replace(c, '')
    body_nc = RE_MV_PREFIX.sub('取景：', body_nc)
    desc = RE_SAY_COLON.sub('', body_nc)
    for w in BANNED:
        if w in desc: err.append('正文出现禁词「%s」%d 处' % (w, desc.count(w)))

    mv_lines = [l for l in desc.split('\n') if l.startswith('取景：')]
    still_cnt = fast_cnt = 0
    for line in mv_lines:
        still = bool(RE_STILL.search(line))
        still_cnt += 1 if (still or '，静，' in line) else 0
        fast_cnt += 1 if RE_FAST.search(line) else 0
        for m in RE_AMP.finditer(line):
            why = AMP_WHY[m.lastgroup]
            if not (still and why in ('横穿全场', '跟拍跑追')):
                err.append('运镜幅度超标（%s）：…%s…' % (why, line[max(0, m.start() - 8):m.start() + 12]))
    if mv_lines and still_cnt * 10 < len(mv_lines) * 3: warn.append('定机 %d/%d 段，低于三成' % (still_cnt, len(mv_lines)))
    if mv_lines and fast_cnt * 20 > len(mv_lines): warn.append('快速运镜 %d/%d 段，超 5%% 上限' % (fast_cnt, len(mv_lines)))

    for m in RE_RATIO.finditer(body_nc): err.append('出现光比数值：…%s…' % body_nc[max(0, m.start() - 10):m.start() + 10].replace('\n', ' '))
    desc_scan = '\n'.join(l for l in desc.split('\n') if l.startswith(('【', '一句话', '光影', '取景：')))
    for m in RE_PRONOUN.finditer(desc_scan): err.append('描述层代词：…%s…' % desc_scan[max(0, m.start() - 10):m.start() + 8].replace('\n', ' '))
    for m in RE_REL_POS.finditer(desc_scan): err.append('跨镜/跨段相对站位词（生视频须直写实位）：…%s…' % desc_scan[max(0, m.start() - 6):m.end() + 6].replace('\n', ' '))
    for ch in SYMBOLS:
        if ch in text: err.append('出现符号「%s」%d 处' % (ch, text.count(ch)))
    if "'" in text: warn.append('出现半角撇号 %d 处' % text.count("'"))

    people, used, appear, ref_bg = [n for n, _ in doc['cards']], set(), Counter(), set()
    for blk in blocks:
        for n in blk['people']: used.add(n); appear[n] += 1
        ref_bg |= blk['bg_ids']
    for n in sorted(used - set(people)): err.append('人物栏出现「%s」，但没建卡' % n)
    for n in people:
        if n not in body: err.append('人物卡「%s」没在正文出现' % n)
        if n not in used: err.append('人物卡「%s」没在任何分镜人物栏出现' % n)
    for n, txt in doc['cards']:
        if '男' not in txt and '女' not in txt: err.append('人物卡「%s」没写性别（男／女）' % n)
    bg_set = set(doc['bgs'])
    for x in sorted(ref_bg - bg_set): err.append('引用了未定义的背景卡 %s' % x)
    for x in sorted(bg_set - ref_bg): err.append('背景卡 %s 没有被任何分镜引用' % x)
    if len(doc['bgs']) != len(bg_set): err.append('背景卡编号重复')

    got, nopunct, multi, halfp = Counter(), [], [], []
    for ln in body.split('\n'):
        if '「' in ln and not ln.startswith('【'): err.append('有台词不在分段行内：%s' % ln[:60]); break
    for blk in blocks:
        for s in blk['segs']:
            for q in s['say']:
                q = q.strip()
                if not q: continue
                got[dkey(q)] += 1
                if q[-1] not in '。！？…': nopunct.append(q)
                else:
                    core = q.replace('……', '')
                    if len(core) >= 2 and core[-1] in '。！？' and core[-2] in '。！？': multi.append(q)
                if RE_HALFP.search(RE_NUM_DOT.sub('', q)): halfp.append(q)
    if nopunct: err.append('台语句末缺标点 %d 句：%s' % (len(nopunct), nopunct[:6]))
    if multi: err.append('台语句末标点叠用 %d 句：%s' % (len(multi), multi[:6]))
    if halfp: warn.append('台词里出现半角标点 %d 句：%s' % (len(halfp), halfp[:4]))

    i5 = RE_SEC5.search(text)
    if i5 and RE_CN_SUB.search(text[i5.end():]): warn.append('改动说明内部小节用了「一、二、」')
    if meta['bom']: warn.append('文件带 BOM，交付前改存无 BOM')
    if meta['crlf'] == 0 and meta['lf'] > 0: warn.append('换行是 LF，交付要 CRLF')

    src_say_cnt = src_shot_cnt = 0
    if src_doc:
        sc = src_doc['shots']; src_shot_cnt = sum(len(v) for v in sc.values()); seg_notes = []
        free_time = plot_mode or (head_mode is not None)
        for i, blk in enumerate(blocks, 1):
            if i not in sc:
                if not free_time: err.append('分镜%d 超出源稿镜数（优化模式不许加镜）' % i)
                continue
            ss, ref2 = [round(s['en'] - s['st'], 2) for s in blk['segs']], [x[0] for x in sc[i]]
            if merge_mode or free_time:
                if abs(sum(ss) - sum(ref2)) > 1e-6:
                    (seg_notes if free_time else err).append('分镜%d 总时长 %g ≠ 源稿 %g' % (i, round(sum(ss), 2), round(sum(ref2), 2)))
            elif len(ss) != len(ref2) or any(abs(p - q) > 1e-6 for p, q in zip(ss, ref2)): err.append('分镜%d 段长 %s ≠ 源稿 %s' % (i, ss, ref2))
        sd = Counter(dkey(x) for shs in sc.values() for sh in shs for x in sh[2])
        src_say_cnt, miss, extra = sum(sd.values()), sd - got, got - sd
        if free_time and (miss or extra): warn.append('台词重写差异：缺 %d 句／多 %d 句' % (sum(miss.values()), sum(extra.values())))
        else:
            if miss: err.append('台词缺 %d 句：%s' % (sum(miss.values()), list(miss)[:6]))
            if extra: err.append('台词多 %d 句：%s' % (sum(extra.values()), list(extra)[:6]))
        if seg_notes: warn.append('改剧情/改开头自由调时 %d 镜：%s' % (len(seg_notes), '；'.join(seg_notes[:8])))
        if not sc: warn.append('源稿没解析到「视频编号＋镜头」')
    return err, warn, {'blocks': len(blocks), 'segs': seg_cnt, 'tot': round(tot, 1), 'got': got, 'appear': appear, 'cards': len(doc['cards']), 'bgs': len(doc['bgs']), 'src_shots': src_shot_cnt, 'src_say': src_say_cnt}


def check_timeline(doc, opt=None):
    opt, rows, shot_rows, warn_dur, gaps = dict(TL_DEFAULT, **(opt or {})), [], [], [], []
    for blk in doc['blocks']:
        if blk['dur'] is None: continue
        no, dur, segs, lens, needs, prev_en, bad_gap = blk['no'], blk['dur'], blk['segs'], [], [], 0.0, False
        for k, s in enumerate(segs, 1):
            if abs(s['st'] - prev_en) > 1e-6: bad_gap = True
            prev_en, L, nd = s['en'], s['len'], need_sec(s['line'], opt)
            lens.append(L); needs.append(nd); rows.append((no, k, L, nd, round(nd - L, 2)))
        if bad_gap or (segs and abs(segs[-1]['en'] - dur) > 1e-6): gaps.append(no)
        shot_rows.append((no, dur, sum(lens), len(segs), lens, needs))
        if abs(sum(lens) - dur) > 0.01: warn_dur.append((no, dur, sum(lens)))
    return {'rows': rows, 'shot_rows': shot_rows, 'heavy': [r for r in rows if r[4] >= opt['tol']],
            'over': [r for r in shot_rows if r[1] > opt['cap'] + 1e-9], 'tight': [r for r in shot_rows if abs(r[1] - opt['cap']) < 0.01],
            'warn_dur': warn_dur, 'gaps': gaps, 'opt': opt}


def check_tagcheck(doc, src_doc, plot=False, head=0):
    err, warn, sc = {'cut': [], 'tag': [], 'dur': [], 'say': []}, [], src_doc['shots']
    for blk in doc['blocks']:
        no, dur, segs = blk['no'], blk['dur'] or 0.0, blk['segs']
        if no not in sc:
            if plot or (head and no <= head):
                warn.append((no, '新增分镜（改剧情/改开头允许加镜）'))
            else:
                err['cut'].append((no, '源稿没有这个视频编号'))
            continue
        shots, prev = sc[no], 0.0
        for s in segs:
            if abs(s['st'] - prev) > 1e-6: err['cut'].append((no, '段界不接：%g 起，前段止 %g' % (s['st'], prev)))
            prev = s['en']
        total, ssum = round(sum(s['en'] - s['st'] for s in segs), 2), round(sum(x[0] for x in shots), 2)
        if abs(total - dur) > 1e-6: err['dur'].append((no, '段长和 %g ≠ 时长字段 %g' % (total, dur)))
        got_all, want_all = [dkey(x) for s in segs for x in s['say']], [dkey(x) for sh in shots for x in sh[2]]
        if plot or (head and no <= head):
            if len(segs) > len(shots): warn.append((no, '段数 %d 超源稿镜头 %d' % (len(segs), len(shots))))
            if got_all != want_all: warn.append((no, '台词已重写：成品 %d 句／源稿 %d 句' % (len(got_all), len(want_all))))
            continue
        if abs(ssum - dur) > 1e-6: err['dur'].append((no, '源稿镜头和 %g ≠ 时长字段 %g' % (ssum, dur)))
        idx = 0
        for s in segs:
            want, acc, start = round(s['en'] - s['st'], 2), 0.0, idx
            while idx < len(shots) and acc < want - 1e-6: acc += shots[idx][0]; idx += 1
            if abs(round(acc, 2) - want) > 1e-6: err['cut'].append((no, '段 [%g-%g] 反推 %g ≠ %g' % (s['st'], s['en'], round(acc, 2), want))); continue
            real = shots[start][1] if start < len(shots) else ''
            if s['new']:
                if shot_of(s['tag']) != shot_of(real): err['tag'].append((no, '段 [%g-%g] 景别「%s」应为「%s」' % (s['st'], s['en'], shot_of(s['tag']) or '？', shot_of(real) or '？')))
            elif RE_DOT.sub('', real).replace('镜头', '机位').strip() != RE_DOT.sub('', s['tag']).replace('镜头', '机位').strip():
                err['tag'].append((no, '段 [%g-%g] 标签「%s」应为「%s」' % (s['st'], s['en'], s['tag'], real)))
            expect, got_k = [dkey(x) for sh in shots[start:idx] for x in sh[2]], [dkey(x) for x in s['say']]
            if expect != got_k: warn.append((no, '段 [%g-%g] 台词 %d 句／源稿 %d 句' % (s['st'], s['en'], len(got_k), len(expect))))
        if idx != len(shots): err['cut'].append((no, '镜头只吃到 %d／%d' % (idx, len(shots))))
        if got_all != want_all: err['say'].append((no, '整镜 %d 句／源稿 %d 句' % (len(got_all), len(want_all))))
    if head:
        keep = ('段界不接', '段长和', '源稿镜头和', '源稿没有这个视频编号')
        for key in ('cut', 'tag', 'say'):
            stay = []
            for no, msg in err[key]:
                if no <= head and not msg.startswith(keep): warn.append((no, '［界内重写］' + msg))
                else: stay.append((no, msg))
            err[key] = stay
    return err, warn


def check_headcheck(doc, src_doc, within=None):
    blocks, sc = doc['blocks'], src_doc['shots']
    out_map, n = {b['no']: b for b in blocks}, max(len(blocks), max(sc.keys()) if sc else 0)
    within, bad, over = (n if within is None else within), [], []
    for i in range(1, n + 1):
        blk, shs = out_map.get(i), sc.get(i)
        sd, sc_c = (round(sum(x[0] for x in shs), 2) if shs is not None else None), Counter(dkey(x) for sh in (shs or []) for x in sh[2])
        if blk is None:
            bad.append((i, '界内' if i <= within else '界外', True, True, sd, 0.0, sc_c, Counter()))
            if i > within: over.append(i)
            continue
        od, gc = round(sum(s['en'] - s['st'] for s in blk['segs']), 2), Counter(dkey(q) for s in blk['segs'] for q in s['say'])
        dly, dur = sc_c != gc, (sd is not None and abs(od - sd) > 1e-6)
        if dly or dur:
            bad.append((i, '界内' if i <= within else '界外', dly, dur, sd, od, sc_c, gc))
            if i > within: over.append(i)
    return {'n': n, 'within': within, 'bad': bad, 'over': over}


def check_coherence(doc, within=0):
    blocks, seen_props, seams, issues = doc['blocks'], set(), [], 0
    for k in range(len(blocks) - 1):
        a, b = blocks[k], blocks[k + 1]
        if (within and a['no'] > within) or not a['segs'] or not b['segs']: continue
        sa, sb = a['segs'][-1], b['segs'][0]
        ta, who_a, line_a = (('%s：「%s」' % sa['say_pairs'][-1],) + sa['say_pairs'][-1]) if sa['say_pairs'] else ('（无台词）', None, '')
        hb, who_b, line_b = (('%s：「%s」' % sb['say_pairs'][0],) + sb['say_pairs'][0]) if sb['say_pairs'] else ('（无台词）', None, '')
        flags, same_bg = [], (bool(a['bg_ids'] & b['bg_ids']) if (a['bg_ids'] and b['bg_ids']) else (a['bg_raw'][:3] == b['bg_raw'][:3]))
        if line_a.endswith(('？', '?')):
            flags.append(('问句没人接：%s 问→%s' % (who_a, who_b or '没人')) if who_b in (None, who_a) else ('问句接口：%s 问→%s' % (who_a, who_b)))
        if same_bg and who_b and who_b not in a['people']: flags.append('同场人物凭空：%s 上镜未出场' % who_b)
        if same_bg:
            for w in ENTER_W:
                if w in sb['line']: flags.append('入场重复：同场又写「%s」' % w); break
            a_d, a_n = any(w in a['light'] for w in DAY_W), any(w in a['light'] for w in NIGHT_W)
            b_d, b_n = any(w in b['light'] for w in DAY_W), any(w in b['light'] for w in NIGHT_W)
            if ((a_d and b_n and not a_n) or (a_n and b_d and not a_d)) and not any(w in sb['line'] or w in b['light'] for w in TIME_CUE):
                flags.append('昼夜突跳：同场昼夜反转无时间过渡')
        blob = ''.join(s['line'] for s in a['segs'])
        for p in PROPS_W:
            if p in sb['line'] and p not in blob and p not in seen_props: flags.append('道具首现：%s' % p); break
        seen_props.update(p for p in PROPS_W if p in blob)
        issues += len(flags); seams.append((a['no'], b['no'], ta, sa['emo'][1], hb, sb['emo'][0], flags))
    return {'shots': len(blocks), 'seams': seams, 'issues': issues, 'within': within}


def main():
    args = sys.argv[1:]
    if not args or args[0] != 'check':
        raise SystemExit('用法：python sbcore.py check [--merge] [--plot] [--head N] [--within N] [源稿.txt] 成品.txt')
    args, merge_m, plot_m, head_m, within_m, skip = args[1:], '--merge' in args, '--plot' in args, None, None, set()
    for i, a in enumerate(args):
        if a == '--head' and i + 1 < len(args): head_m = int(args[i + 1]); skip.add(i + 1)
        elif a == '--within' and i + 1 < len(args): within_m = int(args[i + 1]); skip.add(i + 1)
    files = [a for i, a in enumerate(args) if not a.startswith('--') and i not in skip]
    src_doc = parse_src(read_text(files[0])[0]) if len(files) > 1 else None
    out_text, meta = read_text(files[-1])
    doc = parse_out(out_text)
    err, warn, st = check_verify(doc, meta, src_doc, merge_m, plot_m, head_m)
    tl, coh, rc = check_timeline(doc), check_coherence(doc, within_m or 0), (1 if err else 0)
    print('=== 综合快检：%s ===\nverify: %d 镜 / %d 段 / %gs / ERR %d / WARN %d' % (os.path.basename(files[-1]), st['blocks'], st['segs'], st['tot'], len(err), len(warn)))
    for e in err[:20]: print('  ✗ %s' % e)
    print('timeline: 需加长 %d 段 / 超15s %d 镜 / 段界异常 %d 镜' % (len(tl['heavy']), len(tl['over']), len(tl['gaps'])))
    if src_doc:
        te, _ = check_tagcheck(doc, src_doc, plot_m, head_m or 0)
        t_err = sum(len(v) for v in te.values())
        print('tagcheck: 异常 %d' % t_err); rc |= 1 if t_err else 0
        if within_m is not None:
            hc = check_headcheck(doc, src_doc, within_m)
            print('headcheck (--within %d): 界外异常 %d 镜' % (within_m, len(hc['over']))); rc |= 1 if hc['over'] else 0
    print('coherence (剧情连贯性): 接缝 %d 处 / 疑点 %d 条' % (len(coh['seams']), coh['issues']))
    return rc


if __name__ == '__main__': sys.exit(main())
