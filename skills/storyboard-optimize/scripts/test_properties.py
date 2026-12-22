# -*- coding: utf-8 -*-
"""storyboard-optimize 属性测试与历史 Bug 回归套件。用法：python test_properties.py"""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import merge as merge_mod  # noqa: E402
import sbcore  # noqa: E402

rng = random.Random(20261210)


def make_doc(blocks_spec, people_cards=None, bg_cards=None, extra_body_prefix=''):
    people_cards = people_cards or ['1. 老王：男，五十岁农村大叔。', '2. 小李：女，三十岁村干部。']
    bg_cards = bg_cards or ['背景A 村口院子：冬日雪地院子。', '背景B 农家客厅：暖黄灯光屋里。']
    lines = ['全片横屏 16:9。', '', '一、人物提示词'] + people_cards + [
        '', '二、背景提示词（A—B）'] + bg_cards + [
        '', '三、道具与服装提示词', '1. 道具：木桌与果筐。', '', '四、分镜正文', '']
    if extra_body_prefix:
        lines.append(extra_body_prefix)
    for idx, spec in enumerate(blocks_spec, 1):
        no = spec.get('no', idx)
        dur = spec.get('dur', 8.0)
        people = spec.get('people', '老王')
        bg = spec.get('bg', '背景A 村口院子')
        light = spec.get('light', '冬日白天自然日光洒满村口院子，神情清晰。')
        summ = spec.get('sum', '围绕核心冲突展开，老王在背景A 村口院子推动剧情发展，人物动作与神情交代清楚。')
        segs = spec.get('segs', [
            (0.0, 4.0, '景别·机位：中景·平视', '老王皱眉看着院门，眉眼神情真切。老王：「今天这事咋办？」', '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '铺垫→推进', '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
            (4.0, 8.0, '景别·机位：近景·平视', '老王咬牙笑了一声，眉眼舒展。老王：「咱先去看看再说。」', '推镜——随人物情绪起伏慢速前贴两寸，稳稳停在人物眉眼与唇齿动作上。', '推进→定调', '景别锁定85mm f/2.0；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
        ])
        lines.extend([
            f'📌【分镜{no}】', f'时长：{sbcore.fmt_num(dur)}秒', f'分镜人物：{people}',
            f'分镜背景：{bg}', f'一句话说清内容：{summ}', f'光影描述：{light}',
        ])
        for st, en, lab, txt, mv, emo, foc in segs:
            lines.extend([f'【{sbcore.fmt_num(st)}-{sbcore.fmt_num(en)}秒】{lab}。{txt}',
                          f'运镜：{mv}', f'情绪目的：{emo}', f'焦距光圈：{foc}'])
        lines.append('音效：主音效：现场环境底噪与人物真实对白声 辅助音效：微风轻响')
        lines.extend(spec.get('cdecl', sbcore.CDECL))
        if idx < len(blocks_spec):
            lines.extend(['', '————————', ''])
    lines.extend(['', '五、改动说明', '1. 属性测试样稿。'])
    return '\n'.join(lines) + '\n'


def test_1_timeline_contiguity_non_tautology():
    """反例 I1 & 定理 P1：合法连续切分必守恒；任意断档或非零起点必被 timeline 抓出。"""
    for _ in range(50):
        n_seg = rng.randint(2, 4)
        lens = [rng.choice([3.0, 3.5, 4.0, 4.5]) for _ in range(n_seg)]
        dur = round(sum(lens), 1)
        t, segs = 0.0, []
        for L in lens:
            segs.append((t, round(t + L, 1), '景别·机位：中景·平视', '老王皱眉看着院门。老王：「好。」',
                         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '承接→推进',
                         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'))
            t = round(t + L, 1)
        res = sbcore.check_timeline(sbcore.parse_out(make_doc([{'dur': dur, 'segs': segs}])))
        assert res['gaps'] == [] and res['warn_dur'] == [], f'合法切分误报: {res}'

        # 注入断档：第二段起点推后 1.0 秒
        bad_segs = list(segs)
        s1 = bad_segs[1]
        bad_segs[1] = (round(s1[0] + 1.0, 1), round(s1[1] + 1.0, 1)) + s1[2:]
        res_bad = sbcore.check_timeline(sbcore.parse_out(make_doc([{'dur': dur, 'segs': bad_segs}])))
        assert 1 in res_bad['gaps'], '断档未被 timeline 检出（退化回永真 bug）！'


def test_2_merge_idempotency_and_separators():
    """定理 P2 & 历史 Bug（\\r\\r\\n 破坏 CDECL）：merge 幂等、分隔线 = N-1、无 BOM、纯 CRLF。"""
    for n in (1, 2, 5, 12):
        doc_txt = make_doc([{'no': i, 'people': '老王、小李', 'bg': '背景A 村口院子、背景B 农家客厅'} for i in range(1, n + 1)])
        m1 = merge_mod.merge_texts([doc_txt])
        m2 = merge_mod.merge_texts([m1])
        assert m1 == m2, 'merge 不满足幂等性！'
        assert m1.count('————————') == n - 1, f'分隔线数错: {m1.count("————————")} vs {n-1}'
        raw = m1.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
        assert not raw.startswith(b'\xef\xbb\xbf') and b'\r\r\n' not in raw


def test_3_card_format_gender_and_minor_rules():
    """历史 Bug：人物卡写「1. 老王（男）：」导致卡名解析失败；缺性别必报错。"""
    bad_card = make_doc([{'people': '老王'}], people_cards=['1. 老王（男）：五十岁。'], bg_cards=['背景A 村口院子：雪地。'])
    err, _, _ = sbcore.check_verify(sbcore.parse_out(bad_card), {'bom': False, 'crlf': 1, 'lf': 1})
    assert any('没建卡' in e for e in err), '括号写进卡名未被拦截！'

    no_gender = make_doc([{'people': '老王'}], people_cards=['1. 老王：五十岁农民。'], bg_cards=['背景A 村口院子：雪地。'])
    err2, _, _ = sbcore.check_verify(sbcore.parse_out(no_gender), {'bom': False, 'crlf': 1, 'lf': 1})
    assert any('没写性别' in e for e in err2), '人物卡缺性别未被拦截！'


def test_4_angle_whitelist_and_framing_order():
    """历史 Bug：角度「微俯」不在八种内必报错；tagcheck 中「中近景」必须在「近景」前匹配。"""
    assert sbcore.shot_of('景别·机位：中近景·平视') == '中近景'
    assert sbcore.shot_of('中近景固定机位') == '中近景'
    assert sbcore.shot_of('近景·平视') == '近景'
    bad_ang = make_doc([{'people': '老王', 'bg': '背景A 村口院子', 'segs': [
        (0.0, 4.0, '景别·机位：特写·微俯', '老王皱眉看着院门。老王：「好。」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '承接→推进',
         '景别锁定85mm f/2.0；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
    ], 'dur': 4.0}], people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。'])
    err, _, _ = sbcore.check_verify(sbcore.parse_out(bad_ang), {'bom': False, 'crlf': 1, 'lf': 1})
    assert any('不在八种内' in e for e in err), '非法角度「微俯」未被拦截！'


def test_5_banned_words_pronouns_and_ratio_slice():
    """反例 I3a & 历史 Bug：禁词/描述层代词必拦截；光比报错必须切 body_nc 而非 text。"""
    bad = make_doc([{'people': '老王', 'bg': '背景A 村口院子', 'light': '冬日白天光比 3:1 照在脸上。', 'segs': [
        (0.0, 4.0, '景别·机位：中景·平视', '老王皱眉盯着画面，他气得发抖。老王：「他真不是东西！」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '承接→推进',
         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
    ], 'dur': 4.0}], people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。'])
    err, _, _ = sbcore.check_verify(sbcore.parse_out(bad), {'bom': False, 'crlf': 1, 'lf': 1})
    assert any('禁词「画面」' in e for e in err)
    assert any('描述层代词' in e for e in err)
    ratio_errs = [e for e in err if '光比数值' in e]
    assert ratio_errs and '光比' in ratio_errs[0], f'光比切片错位（切到了 text 头部）: {ratio_errs}'


def test_6_mixed_bg_refs_and_src_header_immunity():
    """反例 I3b & I3c：混写「背景A 客厅、B 卧室」同时识别 A 与 B；源稿头部视频编号不污染正文。"""
    doc_txt = make_doc([{'people': '老王', 'bg': '背景A 村口院子、B 农家客厅'}],
                       people_cards=['1. 老王：男，五十岁。'])
    err, _, _ = sbcore.check_verify(sbcore.parse_out(doc_txt), {'bom': False, 'crlf': 1, 'lf': 1})
    assert not any('背景卡 B' in e for e in err), f'混写背景 B 漏检: {err}'

    src_with_hdr = (
        '【人物生成中文提示词】\n1. 老王（视频编号01—02）：大叔。\n\n'
        '【分镜正文】\n视频编号01（总时长8秒）开场\n'
        '镜头01（4秒）中景固定机位\n←承上：老王。\n声音/对白：老王：「今天这事咋办」\n'
        '镜头02（4秒）近景固定机位\n←承上：老王。\n声音/对白：老王：「咱先去看看再说」\n'
    )
    sc = sbcore.parse_src(src_with_hdr)
    assert len(sc['shots'][1]) == 2 and sum(x[0] for x in sc['shots'][1]) == 8.0


def test_7_tagcheck_dkey_and_headcheck_missing_tail():
    """反例 I4 & I5：tagcheck 标点对称；headcheck 必须抓出界外缺镜。"""
    src_txt = (
        '【分镜正文】\n'
        '视频编号01（总时长4秒）第一镜\n镜头01（4秒）中景固定机位\n←承上：开场。\n声音/对白：老王：「你好」\n'
        '视频编号02（总时长4秒）第二镜\n镜头01（4秒）近景固定机位\n←承上：后续。\n声音/对白：老王：「再见」\n'
    )
    out_only_1 = make_doc([{'dur': 4.0, 'people': '老王', 'bg': '背景A 村口院子', 'segs': [
        (0.0, 4.0, '景别·机位：中景·平视', '老王皱眉看着院门。老王：「你好！」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '承接→推进',
         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
    ]}], people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。'])
    hc = sbcore.check_headcheck(sbcore.parse_out(out_only_1), sbcore.parse_src(src_txt), within=1)
    assert 2 in hc['over'], f'headcheck 漏掉界外缺失的第 2 镜！{hc}'

    # dkey 标点对称
    assert sbcore.dkey('你好！') == sbcore.dkey('你好') == sbcore.dkey('『你好。』')


def test_8_coherence_teleport_within_and_daynight():
    """反例 I2 & 新验收规则：同场人物凭空、--within 生效、同场无过渡昼夜突跳必须全部检出。"""
    b1 = {'no': 1, 'dur': 4.0, 'people': '老王', 'bg': '背景A 村口院子', 'light': '冬日白天自然日光。', 'segs': [
        (0.0, 4.0, '景别·机位：中景·平视', '老王皱眉看着院门。老王：「人呢？」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '疑问→悬念',
         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。')]}
    b2 = {'no': 2, 'dur': 4.0, 'people': '小李', 'bg': '背景A 村口院子', 'light': '深夜漆黑夜色笼罩院子。', 'segs': [
        (0.0, 4.0, '景别·机位：中景·平视', '小李皱眉走进院子。小李：「我来了。」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '回应→推进',
         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。')]}
    coh = sbcore.check_coherence(sbcore.parse_out(make_doc([b1, b2])))
    flags = coh['seams'][0][6]
    assert any('同场人物凭空' in f for f in flags), f'未检出同场人物凭空: {flags}'
    assert any('昼夜突跳' in f for f in flags), f'未检出昼夜突跳: {flags}'
    assert any('入场重复' in f for f in flags), f'未检出入场重复: {flags}'


def test_9_plot_and_head_ignore_fixed_time():
    """新规则：改剧情与改开头无视固定时间规则，可自由加时长与加镜；优化模式仍严格锁死。"""
    src_txt = (
        '【分镜正文】\n'
        '视频编号01（总时长8秒）第一镜\n镜头01（4秒）中景固定机位\n←承上：开场。\n声音/对白：老王：「今天这事咋办」\n'
        '镜头02（4秒）近景固定机位\n←承上：后续。\n声音/对白：老王：「咱先去看看再说」\n'
    )
    # 成品加长到 12 秒并加镜到 2 镜
    seg_12 = [
        (0.0, 6.0, '景别·机位：中景·平视', '老王皱眉看着院门，眉眼神情真切。老王：「今天这事咋办？」',
         '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '铺垫→推进',
         '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
        (6.0, 12.0, '景别·机位：近景·平视', '老王咬牙笑了一声，眉眼舒展。老王：「咱先去看看再说。」',
         '推镜——随人物情绪起伏慢速前贴两寸，稳稳停在人物眉眼与唇齿动作上。', '推进→定调',
         '景别锁定85mm f/2.0；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
    ]
    out_doc = sbcore.parse_out(make_doc([
        {'no': 1, 'dur': 12.0, 'people': '老王', 'bg': '背景A 村口院子', 'segs': seg_12},
        {'no': 2, 'dur': 8.0, 'people': '老王', 'bg': '背景A 村口院子'},
    ], people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。']))
    sdoc = sbcore.parse_src(src_txt)
    meta = {'bom': False, 'crlf': 1, 'lf': 1}
    # 改剧情与改开头均放行加时长＋加镜
    err_plot, _, _ = sbcore.check_verify(out_doc, meta, sdoc, merge_mode=True, plot_mode=True)
    err_head, _, _ = sbcore.check_verify(out_doc, meta, sdoc, merge_mode=True, head_mode=2)
    te_plot, _ = sbcore.check_tagcheck(out_doc, sdoc, plot=True)
    te_head, _ = sbcore.check_tagcheck(out_doc, sdoc, head=2)
    assert not err_plot and not err_head, f'改剧情/改开头误拦加时长加镜: {err_plot} / {err_head}'
    assert not any(te_plot.values()) and not any(te_head.values()), f'tagcheck 误拦: {te_plot} / {te_head}'
    # 优化模式仍严格拦截加时长＋加镜
    err_opt, _, _ = sbcore.check_verify(out_doc, meta, sdoc, merge_mode=True)
    assert any('不许加镜' in e for e in err_opt) and any('总时长' in e for e in err_opt), f'优化模式未锁死: {err_opt}'


def test_9y_v514_ai_stability_and_focal_diversity():
    """v5.14.0 硬规则 22/23：单人长段 >7 秒、50mm >55% 与 24mm 挂零均触发提醒，均衡配镜零提醒。"""
    bad_blocks = []
    for idx in range(1, 11):
        bad_blocks.append({
            'no': idx, 'dur': 8.5, 'people': '老王', 'bg': '背景A 村口院子',
            'segs': [(0.0, 8.5, '景别·机位：全景·平视', '老王皱眉看着院门。老王：「今天这事咋办，咱得从头把整件事好好理一理才行！」',
                      '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '【紧】起疑→僵持',
                      '景别锁定50mm f/5.6；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。')],
        })
    bad_doc = sbcore.parse_out(make_doc(bad_blocks, people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。']))
    err, warn, _ = sbcore.check_verify(bad_doc, {'bom': False, 'crlf': 1, 'lf': 1})
    assert not err, f'意外 ERR: {err}'
    assert any('单人长段 >7 秒' in w for w in warn), f'未提醒单人长段: {warn}'
    assert any('50mm 焦段占比' in w for w in warn), f'未提醒 50mm 超 55%: {warn}'
    assert any('24mm 广角为 0 段' in w for w in warn), f'未提醒 24mm 挂零: {warn}'

    good_blocks = []
    focals = [
        ('景别·机位：全景·平视', '景别锁定24mm f/8；焦点落在院门与雪地前景之间；远处房屋虚实层次自然；冬日光影质感饱满；地面与木门纹理清楚。'),
        ('景别·机位：特写·主观', '景别锁定85mm f/2.8；焦点落在前景手掌与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
        ('景别·机位：中景·平视', '景别锁定50mm f/4；焦点落在前景核心人物眉眼与关键道具之间；背景环境虚实层次自然；冬日光影质感饱满；服饰与器物纹理清楚。'),
    ]
    for idx in range(1, 11):
        lab1, foc1 = focals[idx % 3]
        lab2, foc2 = focals[(idx + 1) % 3]
        good_blocks.append({
            'no': idx, 'dur': 8.0, 'people': '老王', 'bg': '背景A 村口院子',
            'segs': [
                (0.0, 4.0, lab1, '老王皱眉看着院门。老王：「今天这事咋办？」',
                 '定格凝视——机位静定不动，稳稳收住人物神态与现场氛围，静，落在视觉焦点上。', '【紧】起疑→僵持', foc1),
                (4.0, 8.0, lab2, '老王嘴角紧抿一言不发捏碎干树枝。',
                 '定格凝视——机位静定不动，稳稳收住无声反应与指节动作，静，落在干树枝上。', '【爆】僵持→决断', foc2),
            ],
        })
    good_doc = sbcore.parse_out(make_doc(good_blocks, people_cards=['1. 老王：男，五十岁。'], bg_cards=['背景A 村口院子：雪地。']))
    err2, warn2, _ = sbcore.check_verify(good_doc, {'bom': False, 'crlf': 1, 'lf': 1})
    assert not err2 and not warn2, f'均衡配镜误报: err={err2}, warn={warn2}'


def test_9y2_v516_fast_speech_and_slow_cue_warn():
    """v5.16.0 硬规则 24：5.8 字/秒快语速核算与非【收】段拖慢词提醒。"""
    # 1. 5.8 字/秒口径验证：29 字对白在新口径下应 <= 5.5s（旧 4.5 口径需 ~7s）
    line = '【0-5.5秒】景别·机位：近景·平视。老赵眉峰一挑脱口而出快语速质问。老赵：「你看看这批冻葡萄，乡亲们大雪天拉了一宿，你说不要就不要？」'
    nd = sbcore.need_sec(line)
    assert 4.5 <= nd <= 5.6, f'5.8 字/秒口径异常: {nd}'
    # 2. 非【收】段出现拖慢词触发提醒，【收】段豁免
    cdecl = '\n'.join(sbcore.CDECL)
    txt = f"""全片横屏 16:9。

一、人物提示词（1 条）
1. 老赵：五十岁，男，身高一米七五，穿墨青棉袄（分镜1）。

二、背景提示词（A 张）
背景A 厂院（分镜1）：雪地厂院。

三、道具提示词（1 条）
1. 酒瓶（分镜1）：棕色酒瓶。

四、分镜正文（1 个）
📌【分镜1】
时长：10秒
分镜人物：老赵
分镜背景：背景A 厂院
一句话说清内容：雪地厂院里穿墨青棉袄的老赵立于门前，眉目硬朗开口回怼并诚恳收尾，无遮挡。
光影描述：阴雪漫射光平铺厂院，面容清晰。
【0-5秒】景别·机位：近景·平视。老赵皱眉慢条斯理开口回怼。老赵：「这批冻葡萄你说不要就不要？」
运镜：定格凝视镜头——机位静定不动，稳稳接住质问微表情，节奏静稳，停在发亮双眼
情绪目的：【爆】刺痛→质问
焦距光圈：景别锁定50mm f/4；焦点精准落在皱眉质问的老赵双眼；背后雪院柔和略虚；漫射冷光照亮墨青棉袄与糙黑脸庞质感。
【5-10秒】景别·机位：近景·平视。老赵眼角含笑一字一句诚恳叮嘱。老赵：「大伙先带一瓶尝鲜，不好喝咱包退！」
运镜：定格凝视镜头——机位静定不动，平实托住诚恳叮嘱，节奏静稳，停在温和眼角
情绪目的：【收】信任→放心
焦距光圈：景别锁定50mm f/4；焦点精准落在温和叮嘱的老赵眉眼；背后雪院柔和略虚；漫射冷光照亮真诚笑纹与棉袄质感。
音效：主音效：寒风轻拂声 辅助音效：老赵快语速质问与诚恳叮嘱声
{cdecl}

五、改动说明
（一）测试。
"""
    doc = sbcore.parse_out(txt)
    err, warn, _ = sbcore.check_verify(doc, {'bom': False, 'crlf': True})
    assert not err, f'预期 0 ERR，实际: {err}'
    slow_warns = [w for w in warn if '拖慢语速词' in w]
    assert len(slow_warns) == 1 and '慢条斯理' in slow_warns[0], f'预期仅拦截非【收】段「慢条斯理」，实际: {slow_warns}'


def test_9y3_v517_cast_cap_warn():
    """v5.17.0 硬规则 22：单镜具名人物 >3 人触发空间错乱提醒，≤3 人＋群像卡零提醒。"""
    cdecl = '\n'.join(sbcore.CDECL)
    def mk(people_line, cards_txt):
        return f"""全片横屏 16:9。

一、人物提示词（4 条）
{cards_txt}

二、背景提示词（A 张）
背景A 车间（分镜1）：红砖发酵车间。

三、道具提示词（1 条）
1. 酒瓶（分镜1）：棕色酒瓶。

四、分镜正文（1 个）
📌【分镜1】
时长：4秒
分镜人物：{people_line}
分镜背景：背景A 车间
一句话说清内容：红砖发酵车间长桌旁老赵与小梅立于桌前，眼神笃定开口拍板，老张与其余人影远侧静立，无遮挡。
光影描述：暖白工业顶光照亮长桌，层次分明。
【0-4秒】景别·机位：中近景·平视。长桌前老赵眉峰一扬快语速拍板，小梅含笑点头，老张与{people_line.split('、')[-1]}远侧静立。老赵：「咱今天晚上车间开播！」
运镜：定格凝视镜头——机位静定不动，稳稳锁住老赵拍板神态，节奏静稳，停在发亮双眼
情绪目的：【爆】决断→振奋
焦距光圈：景别锁定50mm f/4；焦点精准锁在老赵双眼与身旁小梅；后方车间虚成暖影；顶光照亮墨青棉袄质感。
音效：主音效：车间低沉嗡鸣声 辅助音效：老赵快语速拍板声、句间零停顿
{cdecl}

五、改动说明
（一）测试。
"""
    base3 = """1. 老赵：五十岁，男，身高一米七五，穿墨青棉袄（分镜1）。
2. 小梅：二十五岁，女，身高一米六三，穿砖红羽绒服（分镜1）。
3. 老张：四十八岁，男，身高一米七七，穿藏青工装（分镜1）。"""
    d_bad = sbcore.parse_out(mk('老赵、小梅、老张、陈师傅', base3 + '\n4. 陈师傅：六十岁，男，身高一米七零，穿铁锈红棉马甲（分镜1）。'))
    e1, w1, _ = sbcore.check_verify(d_bad, {'bom': False, 'crlf': True})
    assert not e1, f'预期 0 ERR，实际: {e1}'
    assert any('单镜具名人物 >3 人' in w for w in w1), f'预期触发具名人物 >3 人提醒，实际: {w1}'
    d_ok = sbcore.parse_out(mk('老赵、小梅、老张、工人群像', base3 + '\n4. 工人群像：十名，男五女五，穿冬季工装（分镜1）。'))
    e2, w2, _ = sbcore.check_verify(d_ok, {'bom': False, 'crlf': True})
    assert not e2, f'预期 0 ERR，实际: {e2}'
    assert not any('单镜具名人物 >3 人' in w for w in w2), f'≤3具名+群像不应触发提醒，实际: {w2}'


def test_9z_real_exports_regression_and_benchmark():
    """真实成品回归＋速度基准测试。"""
    pairs = [
        (r'd:\Downloads\12月10号-山葡萄酒-老常.txt', r'd:\Downloads\Antigravity_12月10号-山葡萄酒-老常_改剧情.txt'),
        (r'd:\Downloads\12月10号-山葡萄酒-小孙.txt', r'd:\Downloads\Antigravity_12月10号-山葡萄酒-小孙_改剧情.txt'),
    ]
    for src_p, dst_p in pairs:
        if not (os.path.exists(src_p) and os.path.exists(dst_p)):
            continue
        src_txt, _ = sbcore.read_text(src_p)
        dst_txt, meta = sbcore.read_text(dst_p)
        t0 = time.perf_counter()
        for _ in range(20):
            sdoc = sbcore.parse_src(src_txt)
            odoc = sbcore.parse_out(dst_txt)
            err, _, _ = sbcore.check_verify(odoc, meta, sdoc, merge_mode=True, plot_mode=True)
            tl = sbcore.check_timeline(odoc)
            te, _ = sbcore.check_tagcheck(odoc, sdoc, plot=True)
            sbcore.check_coherence(odoc)
        dt_ms = (time.perf_counter() - t0) * 1000 / 20.0
        assert not err, f'{os.path.basename(dst_p)} verify 失败: {err[:5]}'
        assert not tl['gaps'] and not tl['over'], f'{os.path.basename(dst_p)} timeline 失败'
        assert not any(te.values()), f'{os.path.basename(dst_p)} tagcheck 失败: {te}'
        print(f'  [BENCH] {os.path.basename(dst_p)}: 4合1全检均值 {dt_ms:.2f} ms/次')


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    for fn in tests:
        fn()
        print(f'  ✓ {fn.__name__}')
    print(f'全部 {len(tests)} 项属性与回归测试通过。')
    return 0


if __name__ == '__main__':
    sys.exit(main())
