import json
import math
import os
import re
from collections import deque

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
ATLAS_JSON_PATH = os.path.join(SCRIPT_DIR, "poe2_atlas_1_0_tw.json")
OUT_HTML = os.path.join(ROOT_DIR, "index.html")

with open(ATLAS_JSON_PATH, encoding="utf-8") as f:
    atlas_raw = json.load(f)

nodes = atlas_raw["nodes"]
groups = atlas_raw.get("groups", {})
constants = atlas_raw.get("constants", {})
skills_per_orbit = constants.get("skillsPerOrbit", [1, 12, 24, 24, 72, 72, 72, 24, 72, 144])
orbit_radii = constants.get("orbitRadii", [0, 82, 162, 335, 493, 662, 846, 248, 1086, 1326])


def node_pos(n):
    g = groups.get(str(n.get("group", "")), {})
    gx, gy = g.get("x", 0), g.get("y", 0)
    orb = n.get("orbit", 0)
    idx = n.get("orbitIndex", 0)
    r = orbit_radii[orb] if orb < len(orbit_radii) else 0
    cnt = skills_per_orbit[orb] if orb < len(skills_per_orbit) else 1
    ang = 2 * math.pi * idx / cnt - math.pi / 2
    return round(gx + r * math.cos(ang), 1), round(gy + r * math.sin(ang), 1)


def clean_poe_text(s):
    if not s:
        return ""
    s = re.sub(r"<br\s*/?>", " / ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"\[[^\|\]]+\|([^\]]+)\]", r"\1", s)
    s = re.sub(r"\[([^\]]+)\]", r"\1", s)
    s = s.replace("Fracturing Orb", "破裂石")
    return re.sub(r"\s+", " ", s).strip()


def is_internal_stat_line(s):
    return bool(re.fullmatch(r"[a-z0-9_ +%\-\.]+", s.strip()))


adj = {}
for nid, n in nodes.items():
    if nid == "root":
        continue
    sid = str(nid)
    for c in n.get("connections", []):
        cid = str(c["id"]) if isinstance(c, dict) else str(c)
        adj.setdefault(sid, set()).add(cid)
        adj.setdefault(cid, set()).add(sid)
    for o in n.get("out", []):
        cid = str(o)
        adj.setdefault(sid, set()).add(cid)
        adj.setdefault(cid, set()).add(sid)

START = "25703"
q = deque([START])
core_ids = {START}
while q:
    u = q.popleft()
    for v in adj.get(u, []):
        if v in nodes and v not in core_ids:
            if nodes[v].get("name", "").startswith("[DNT]"):
                continue
            core_ids.add(v)
            q.append(v)

PLAN = [
    # Phase 1: 起手保門票＋神殿練等＋解鎖輻照碑牌 (1~10點)
    ("43159", 1, None, "起點往【左二】點出神殿：神殿機率 +300%，刷圖撿 Buff 又快又安全。"),
    ("56321", 1, None, "神殿效果＋持續時間都 +50%，前期清圖手感大升級。"),
    ("35678", 1, "選「啟蒙神殿」（經驗值 +15% 且全膜拜者送超高經驗）", "惡魔貓激推起手支線！前期練等衝 78 級穿中配最快（滿等後可隨時免費切「追尋神殿」加掉落）。"),
    ("23851", 1, None, "⭐ 核心必搶！解鎖掉落「輻照先行者碑牌」＋頭目換界石 +10%＋魔法怪 +110%。"),
    ("17096", 1, None, "往左走「山地嫻熟」：山地區域物品數量 +20%、神殿效果 +60%、開箱送神殿 Buff。"),
    ("59620", 1, None, "⭐ 必點！頭目換界石再 +10%、稀有怪多 1 條詞綴（掉寶翻倍）、碑牌數量 +10%。"),
    ("52474", 1, "選「魔法怪群 25% 機率額外 1 條詞綴」", "吃滿前面「億萬年的汙染」每詞綴 +5% 稀有度；想怪多好刷也可隨時切「+30% 怪群大小」。"),
    ("64838", 1, "選「稀有怪物 +25% 效用」（剛進異界覺得怪太硬可先切「+15% 掉落稀有度」）", "多選分支可隨時免費換！效用越高掉落越肥，穿受祈聖君後切回 +25% 效用。"),
    ("21512", 1, None, "⭐ 換界石再 +10%、碑牌數量再 +10%、稀有怪最大詞綴再 +1！"),
    ("16758", 1, "選「怪物 +25% 效用」（初期怕死可先切「+15% 物品稀有度」）", "全圖怪物效用大增，跟死敵崛起疊起來開始有感噴通貨。"),

    # Phase 2: 直衝提款機「山地精通＋60%碑牌」＆「卓越之境（點金碑牌）」＆破裂石 (11~22點)
    ("41094", 2, None, "走左線神殿往上爬，多 1 群膜拜怪＋25% 雙神殿效果。"),
    ("14472", 2, "必選「神殿 25% 機率進頭目戰重施增益」", "⚠️ 切勿選施加在頭目身上，遇到回復神殿會害王打不死！"),
    ("36527", 2, "選「1 個額外保險箱」或「1 座額外神殿」", "有強化地圖頭目的圖直接白送額外機制。"),
    ("52081", 2, None, "⭐ 淨化區多 8 群淨化怪，且淨化怪有機率直接掉「破裂石（~4.3D）」！"),
    ("35272", 2, "必選「召喚法陣（25%額外詞綴＋5%直接掉破裂石）」", "惡魔貓重點推薦！淨化區打法陣頭目直接拚 4.3D 破裂石大獎。"),
    ("58273", 2, None, "⭐⭐ 質變核心！解鎖「碑牌升級稀有＋1詞綴（點金碑牌）」、開放掉卓越裝、頭目換界石 +15%。"),
    ("39795", 2, "必選「增加 60% 找到的碑牌數量」", "⭐⭐ 新手脫貧提款機！點出這顆後，在地圖上專走「山地」配 3 輻照碑牌，深淵碑牌 1 顆就能賣 ~16C！"),
    ("2427",  2, "選「增加 20% 寶箱含有的通貨」（缺金幣可隨時切「+60% 金幣」）", "走水域地圖時開箱多噴通貨。"),
    ("717",   2, "選「增加 20% 怪物效用」", "草原地形免費多 20% 效用。"),
    ("13897", 2, None, "從卓越之境往右接通「浩劫覺醒」，強化腐化圖稀有怪詞綴。"),
    ("49430", 2, "必選「崇高石有 15% 機率改為掉落混沌石」", "⭐ 1.0 經濟下 1C ≈ 16.4 Ex，把掉地上的崇高變混沌超賺！"),
    ("54111", 2, "選「增加 10% 怪物效用」", "沙漠地形加效用，之後配合法里登城市轉沙漠吃滿。"),

    # Phase 3: 衝頂部三神力（聖母／聖祖／神性之力）＋ 城市雙生態 ＋ 召喚法陣出城塞王 (23~39點)
    ("39067", 3, None, "城市區多額外稀有怪＋怪群大小，準備串接頂部神點。"),
    ("28472", 3, None, "城市區 20% 被入侵，有機會出城塞頭目＋30% 卓越物品。"),
    ("45829", 3, "選「擊敗5名強大地圖頭目時會使城塞頭目達到巔峰之力」（推一般圖可切 3）", "打城塞王前切【選 2】讓城塞頭目達巔峰多掉 2–3D 危機碎片；平常推一般圖／刷堡壘可隨時免費切【選 3】幫周圍地圖撒聯盟詞綴；⚠️ 別選 1（會扣 25% 碑牌固定詞綴效果，通常較虧）。"),
    ("30270", 3, "選「沙漠」（加效用）或農碑牌期間選「山地」（+60% 碑牌）", "讓法里登城市同時吃到沙漠／山地精通的雙重加成。"),
    ("54245", 3, "必選「沼澤」", "讓艾茲麥城市同步享受「崇高石 15% 改掉混沌石」！"),
    ("64675", 3, "選「水域」（多通貨箱）或「森林」（多稀有怪）", "讓瓦爾城市享雙生態加成。"),
    ("20254", 3, None, "⭐ 城市區域召喚法陣 5% 直接召出「城塞頭目」噴 2–3D 危機碎片！"),
    ("29194", 3, None, "⭐⭐ 頂部三大神點之一：每個碑牌 +3% 換界石詞綴效果，全面放大地圖收益。"),
    ("23554", 3, None, "⭐⭐ 頂部最終神點：碑牌再 +1 最大詞綴，8% 開圖不消耗碑牌，異常圖頭目機率噴族裔輔助！"),
    ("56668", 3, None, "⭐⭐ 頂部三大神點之一：頭目物品數量 +15%、每個碑牌再 +5% 碑牌固定詞綴效果。"),
    ("20023", 3, None, "補神殿強化：法里登城市多 1 座神殿，且神殿必被稀有怪群膜拜。"),
    ("50672", 3, None, "強化保險箱：20% 嚴密保險箱、每詞綴 +2% 物品數量。"),
    ("33910", 3, None, "先行者高塔揭露範圍 +33%，打完送周遭 3 圖遠古詞綴。"),
    ("33009", 3, None, "打完遠古詞綴圖 50% 機率再往鄰圖擴散 1 條。"),
    ("5401",  3, "選「增加 18% 稀有怪物」（或「+60% 族裔輔助機率」）", "森林地形額外收益。"),
    ("32649", 3, "選「召喚法陣」", "強化頭目地圖多送召喚法陣，連動破裂石與城塞王。"),
    ("55675", 3, "選「召喚法陣」或「保險箱」", "所選內容出現機率直接 +300%。"),

    # Phase 4: 中前期補回下路強點＆75點收尾補滿 (40~75點)
    ("62781", 4, None, "從適應性生物學往下接通「草原嫻熟」，準備拿中路神點「億萬年的惡化」。"),
    ("46509", 4, None, "⭐ 億萬年的惡化（可提前在 Phase 2 順路補）：每區複製 1 隻稀有怪＋頭目換界石 +10%＋稀有怪 +75%！"),
    ("53605", 4, None, "沙漠嫻熟：沙漠區稀有怪直接「雙倍效用」！（很肥，中後期必補）。"),
    ("26077", 4, None, "下路右二「瑟雷的遺產」：召喚法陣機率 +300%，10% 幫鄰圖升級強化頭目。"),
    ("47355", 4, None, "召喚法陣頭目 25% 多 1 條詞綴、10% 召雙頭目（連動破裂石！）。"),
    ("54341", 4, "選「召喚法陣的頭目很強大」", "頭目升級為強化頭目，掉落跟換界石都更多。"),
    ("1621",  4, None, "⭐ 億萬年的宰制：解鎖掉落「總督先行者碑牌」＋頭目換界石再 +10%！"),
    ("9735",  4, None, "沼澤嫻熟：召喚法陣 +100%、稀有怪 15% 變隨機地圖頭目。"),
    ("53343", 4, None, "非城市召喚法陣 5% 變致命地圖頭目，總督碑牌同步強化法陣頭目。"),
    ("16895", 4, None, "水域嫻熟：水域魔法怪群 25% 多 1 條詞綴＋神殿 +100%。"),
    ("9153",  4, None, "保險箱機率 +300%。"),
    ("58856", 4, None, "稀有保險箱前/後綴各 +1。"),
    ("8652",  4, "選「沒有額外前綴詞綴」", "惡魔貓實測防汙染好前綴，單純拿 +20% 品質。"),
    ("40290", 4, None, "保險箱 15% 可開兩次、不再出現白板基礎保險箱。"),
    ("9447",  4, None, "阿茲莫里魂靈機率 +300%。"),
    ("47296", 4, None, "魂靈可附身頭目並變聖潔魂靈。"),
    ("39487", 4, "選「靈現魂靈」", "靈現魂靈相關產物市價較高。"),
    ("47897", 4, None, "擴大魂靈影響範圍與最大強化量。"),
    ("45795", 4, "選「魂靈不再於周遭無玩家時消失」", "防止魂靈跑掉浪費。"),
    ("38378", 4, None, "被附身怪物掉落魔偶與儀式通道機率 +50%。"),
    ("26531", 4, "選「+25% 聖潔魂靈機率」或「+50% 強化量」", "收尾補魂靈品質。"),
    ("62587", 4, "選「保險箱（必為稀有已汙染滿詞綴）」", "腐化區開箱超肥。"),
    ("1963",  4, None, "盜賊流亡者機率 +300%，10% 額外掉換界石。"),
    ("8064",  4, None, "流亡者裝備最大插槽、傳奇機率 +20%。"),
    ("1242",  4, "選「敏捷」或「力量」", "看當季熱門基底調整。"),
    ("14747", 4, None, "森林流亡者 +100%、10% 變盜賊獵場（1.0.1 新增蝙蝠魔偶產地！）。"),
    ("25768", 4, None, "流亡者 5% 多掉碑牌、10% 成對出現。"),
    ("64253", 4, "必選「飾品」", "有機會拚出高價傳奇魔符／飾品。"),
    ("16378", 4, None, "城市流亡者 +100%、卓越物品 +100%。"),
    ("10745", 4, None, "精髓價格 1.0 較低，放最後再點滿即可。"),
    ("53033", 4, None, "精髓怪多稀有怪與詞綴。"),
    ("63810", 4, "依市價選「生命／速度／混沌」", "隨時可切。"),
    ("35292", 4, None, "2% 掉隨機完美精髓。"),
    ("26988", 4, "選「迅捷／輕快」或「命令（盟友）」", "隨時可切。"),
    ("17073", 4, None, "瓦爾城市多 1 精髓。"),
    ("45387", 4, "選「25% 複製」或「額外汙染一次」", "精髓收尾點。"),
]

allocated = {START}
seen_plan = set()
for idx, (nid, phase, choice, tip) in enumerate(PLAN, 1):
    assert nid in core_ids and nid not in seen_plan
    assert adj.get(nid, set()) & allocated, f"Step {idx} ({nid}) disconnected!"
    allocated.add(nid)
    seen_plan.add(nid)

plan_map = {nid: {"step": idx, "phase": phase, "choice": choice, "tip": tip} for idx, (nid, phase, choice, tip) in enumerate(PLAN, 1)}

SHORT_EFFECT = {
    # Phase 1 (1-10)
    "43159": "神殿機率+300%",
    "56321": "神殿效/時+50%",
    "35678": "啟蒙神殿(+15%經驗)",
    "23851": "輻照碑+換界石",
    "17096": "山地+20%掉量",
    "59620": "稀有+1詞+10%碑",
    "52474": "魔法怪25%+1詞",
    "64838": "稀有怪+25%效用",
    "21512": "稀有+1詞+10%碑",
    "16758": "全怪+25%效用",
    # Phase 2 (11-22)
    "41094": "神殿多怪+雙效",
    "14472": "進王房重施神殿",
    "36527": "王圖+額外保險箱",
    "52081": "淨化怪掉破裂石",
    "35272": "法陣5%掉破裂石",
    "58273": "解鎖點金碑牌",
    "39795": "山地+60%碑牌量",
    "2427":  "水域寶箱+20%通貨",
    "717":   "草原+20%怪效用",
    "13897": "腐化稀有+詞綴",
    "49430": "崇高15%變混沌",
    "54111": "沙漠+10%怪效用",
    # Phase 3 (23-39)
    "39067": "城市多稀有怪",
    "28472": "城市入侵出城塞王",
    "45829": "城塞王達巔峰(推圖切3)",
    "30270": "城市轉山地(刷效切1)",
    "54245": "城市轉沼澤(變混沌)",
    "64675": "城市轉水域(或1森林)",
    "20254": "城法陣5%城塞王",
    "29194": "碑牌強化換界石",
    "23554": "碑+1詞/8%不消耗",
    "56668": "碑牌互強+5%",
    "20023": "神殿必配稀有怪",
    "50672": "保險箱詞+掉量",
    "33910": "高塔+3遠古詞",
    "33009": "遠古詞50%擴散",
    "5401":  "森林+18%稀有怪",
    "32649": "王圖+召喚法陣",
    "55675": "召喚法陣+300%",
    # Phase 4 (40-75)
    "62781": "草原+6%怪群",
    "46509": "複製1稀有+門票",
    "53605": "沙漠稀有2倍效",
    "26077": "召喚法陣+300%",
    "47355": "法陣+1詞/雙王",
    "54341": "法陣頭目變強大",
    "1621":  "總督碑+換界石",
    "9735":  "沼澤稀有15%王",
    "53343": "法陣5%致命王",
    "16895": "水域神殿+魔詞",
    "9153":  "保險箱+300%",
    "58856": "稀有箱前後+1",
    "8652":  "箱不加前綴(+20品)",
    "40290": "箱15%開兩次",
    "9447":  "魂靈+300%",
    "47296": "魂靈附王+聖潔",
    "39487": "靈現魂靈",
    "47897": "魂靈強化+50%",
    "45795": "魂靈不消失",
    "38378": "魂靈+50%魔偶",
    "26531": "聖潔魂靈+25%",
    "62587": "腐化滿詞保險箱",
    "1963":  "流亡者+300%",
    "8064":  "流亡者+20%傳奇",
    "1242":  "敏捷流亡者(或1力)",
    "14747": "森林10%獵場",
    "25768": "流亡者5%掉碑",
    "64253": "流亡者掉飾品",
    "16378": "城流亡+卓越裝",
    "10745": "精髓+300%",
    "53033": "精髓多稀有怪",
    "63810": "肉體/生命精髓",
    "35292": "精髓2%完美",
    "26988": "迅捷/輕快精髓",
    "17073": "瓦爾城+1精髓",
    "45387": "汙染精髓25%複製",
}

CHOICE_NUM = {
    "35678": 2,  # 神聖祝福 -> 2: 啟蒙神殿
    "52474": 1,  # 人群演變 -> 1: 魔法怪群25%額外1詞
    "64838": 1,  # 死敵崛起 -> 1: 稀有怪+25%效用
    "16758": 2,  # 前途旅程 -> 2: 怪物+25%效用
    "14472": 1,  # 傳說對決 -> 1: 進頭目重施增益
    "36527": 1,  # 領主影響 -> 1: 額外保險箱 (或2神殿)
    "35272": 2,  # 淨化的恩賜 -> 2: 召喚法陣5%掉破裂石
    "39795": 1,  # 山地精通 -> 1: +60%碑牌數量
    "2427":  1,  # 水域精通 -> 1: +20%寶箱通貨
    "717":   3,  # 草原精通 -> 3: +20%怪物效用
    "49430": 2,  # 沼澤精通 -> 2: 崇高15%改掉混沌
    "54111": 3,  # 沙漠精通 -> 3: +10%怪物效用
    "45829": 2,  # 先行者的歷史 -> 2: 5強大頭目使城塞王達巔峰
    "30270": 2,  # 法里登的歷史 -> 2: 山地 (+60%碑牌；刷效用切1沙漠)
    "54245": 2,  # 艾茲麥的歷史 -> 2: 沼澤 (吃崇高變混沌)
    "64675": 2,  # 瓦爾的歷史 -> 2: 水域 (或1森林)
    "5401":  3,  # 森林精通 -> 3: +18%稀有怪 (或2族裔輔助)
    "32649": 2,  # 領主界域 -> 2: 召喚法陣+重啟符文
    "55675": 6,  # 所選之道 -> 6: 召喚法陣 (或1保險箱)
    "54341": 1,  # 石上之血 -> 1: 召喚法陣頭目很強大
    "8652":  4,  # 匠人準則 -> 4: 沒有額外前綴詞綴
    "39487": 3,  # 未見河流 -> 3: 靈現魂靈
    "45795": 2,  # 隨風而行 -> 2: 魂靈不再消失
    "26531": 1,  # 聖潔樹液 -> 1: +25%聖潔魂靈 (或3強化量)
    "62587": 3,  # 腐化之心 -> 3: 保險箱稀有已汙染滿詞
    "1242":  2,  # 裝備精良的對手 -> 2: 敏捷 (或1力量)
    "64253": 3,  # 傳說之戰 -> 3: 飾品
    "63810": 1,  # 精髓探測 -> 1: 肉體(生命) (或8毀滅)
    "26988": 3,  # 晶化模塊 -> 3: 迅捷/輕快 (或7命令)
    "45387": 2,  # 敗滅晶格 -> 2: 25%複製 (或3額外汙染)
}

svg_nodes, xs, ys = [], [], []
for nid in sorted(core_ids):
    n = nodes[nid]
    x, y = node_pos(n)
    xs.append(x)
    ys.append(y)
    stats = [clean_poe_text(s) for s in n.get("stats", [])]
    variants = []
    for ve in n.get("variantEffects", []):
        if isinstance(ve, dict):
            vname = clean_poe_text(ve.get("name", ""))
            raw_vstats = [clean_poe_text(s) for s in ve.get("stats", []) if not s.startswith("<span class=\"secondary\">")]
            raw_vstats = [s for s in raw_vstats if s and not is_internal_stat_line(s)]
            if not raw_vstats:
                raw_vstats = [clean_poe_text(s) for s in ve.get("stats", [])]
                raw_vstats = [s for s in raw_vstats if s and not is_internal_stat_line(s)]
            vstats = " / ".join(raw_vstats)
            variants.append(f"{vname}：{vstats}" if (vname and vstats) else (vname or vstats))
    pm = plan_map.get(nid, {})
    c_idx = CHOICE_NUM.get(nid)
    raw_choice = pm.get("choice")
    if raw_choice and c_idx:
        choice_str = f"【選 {c_idx}】{raw_choice}"
    else:
        choice_str = raw_choice
    short_str = "起點" if nid == START else SHORT_EFFECT.get(nid, n.get("name", ""))
    raw_icon = n.get("icon", "")
    icon_file = ("./icons/atlas/" + os.path.splitext(os.path.basename(raw_icon))[0] + ".webp") if raw_icon else ""
    svg_nodes.append({
        "id": nid,
        "name": "輿圖起點" if nid == START else n.get("name", ""),
        "short": short_str,
        "icon": icon_file,
        "x": x,
        "y": y,
        "isStart": nid == START,
        "isMulti": bool(variants) or bool(n.get("isKeystone")),
        "isSmall": not n.get("isNotable") and not n.get("isKeystone") and nid != START,
        "stats": stats,
        "variants": variants,
        "step": pm.get("step", 0),
        "phase": pm.get("phase", 0),
        "choice": choice_str,
        "choiceIdx": c_idx,
        "tip": pm.get("tip", "專屬傳奇地圖小點（4 顆可選，最後有餘點再點）。"),
    })

svg_edges, edge_seen = [], set()
for u in core_ids:
    for v in adj.get(u, []):
        if v in core_ids:
            key = tuple(sorted((u, v)))
            if key not in edge_seen:
                edge_seen.add(key)
                svg_edges.append([key[0], key[1]])

bounds = {
    "minX": min(xs) - 250,
    "maxX": max(xs) + 250,
    "minY": min(ys) - 190,
    "maxY": max(ys) + 230,
}

# Hierarchical Catalog: Game -> Season -> Build (extensible for future games/seasons/builds)
CATALOG = {
    "games": [
        {
            "id": "poe2",
            "name": "流亡黯道 2 (PoE2)",
            "short": "PoE2",
            "badge": "國際服",
            "seasons": [
                {
                    "id": "1.0-conquerors",
                    "name": "1.0 瓦爾克拉斯征服者",
                    "short": "1.0.1 征服者",
                    "patch": "v1.0.1",
                    "updated": "2026-12-31",
                    "builds": [
                        {
                            "id": "squire-shattering-palm",
                            "name": "斷罪驍騎｜15倍粉碎掌・囚神杵侍從",
                            "short": "15倍粉碎掌侍從",
                            "char": "斷罪驍騎・侍從實戰",
                            "author": "惡魔貓 DevilCat 流派",
                        }
                    ],
                }
            ],
        }
    ]
}

REGEX_DAILY_SELF = [
    ("⚡ 趕路／普通圖直接抓類型（高價已分倉放最省事）", "輻照|總督", "高價碑牌分開放好後，平常推圖／趕路直接搜這串抓「2 輻照＋1 總督」（或 3 輻照）塞滿 3 洞最快！（掉率解鎖：輻照需輿圖左下『億萬年的汙染』、總督需右下『億萬年的宰制』）", "./icons/tablet_irradiated.webp"),
    ("🔥 核平區／淨化區／強王肥圖挑「自用神詞」", "效用|物品數量|稀有度|怪群|額外稀有怪|換界石", "進核平區、淨化區或高獎勵肥圖前，改貼這串從自用倉挑出效用／數量／稀有怪最肥的碑牌來燒。", "./icons/tablet_boss.webp"),
    ("🚨 洗完先抓「天價高價詞」鎖著賣（別誤燒！）", "無盡深淵|個維里|遺物擁有|額外重骰|褻瀆通貨|金幣|穩定|胎贈", "洗完碑牌先貼這串！亮起來的全部移去賣倉查價賣 C/D（深淵／裂痕／探險／祭祀高價詞），沒亮的輻照／總督放自用倉。", "./icons/orb_chaos.webp"),
    ("🛡️ 探險洗詞快篩（沒亮全部點金洗掉）", "\"個維里\"", "惡魔貓 12/30 實測：探險沒「維里西姆滿溢機率出額外遺物」基本沒價；蛻變→增幅後搜這串，沒亮直接點金洗！", "./icons/tablet_expedition.webp"),
]

REGEX_TABLETS = [
    ("輻照（照耀）碑牌（日常 3 洞主力！）", "效用|變動詞|奇額|外盜", "平常刷圖必帶：區域 +1 等＋強制塞額外機制；沒亮高價詞的直接點金自用，亮「效用＋額外變動詞」可高賣或留著配肥圖。", "./icons/tablet_irradiated.webp"),
    ("總督碑牌（打頭目圖／聖母聖祖殿必帶）", "效用|變動詞|奇額|外盜|物品數量", "有地圖王的格子配 1 顆，強化頭目掉換界石與物品數量；平常缺票或衝王圖必塞。", "./icons/tablet_boss.webp"),
    ("深淵碑牌（白板 ~15–16C，最貴！）", "效用|變動詞|奇額|外盜|無盡深淵|褻瀆通貨|已關閉|深淵詞|道深淵|額外稀有怪", "含「無盡深淵／褻瀆通貨」天價（好詞賣 10–24C+）；前期白板與亮詞優先賣錢換裝。", "./icons/tablet_abyss.webp"),
    ("裂痕碑牌（1.0 金幣車主角！）", "效用|變動詞|奇額|外盜|穩定|胎贈|之血|金幣", "1.0 金幣車都靠裂痕開！裂痕碑牌配「效用／金幣／穩定」出三金怪超貴，千萬別隨便燒掉。", "./icons/tablet_breach.webp"),
    ("祭祀碑牌（洗重骰次數翻倍賣）", "額外變動|傳奇怪物|額外重骰|預兆", "洗出「額外重骰 2–3 次」＋效用能賣高價；自用刷預兆也認這 4 個詞。", "./icons/tablet_ritual.webp"),
    ("探險碑牌（核平區養遺物神級）", "\"效用|變動詞|遺物擁有|個維里\"", "12/30 惡魔貓新版正則！核心認「維里西姆（個維里）＋遺物擁有＋效用＋變動詞」，沒亮直接點金洗。", "./icons/tablet_expedition.webp"),
    ("譫妄碑牌", "效用|變動詞|奇額|生成傳奇|破碎|斷片|召喚|程度", "刷譫妄塗油情緒或鋪譫妄時篩選。", "./icons/tablet_delirium.webp"),
    ("神廟碑牌", "水晶|機率|效用|變動詞|奇額|外盜", "走北方瓦爾神廟做雙腐化時篩選。", "./icons/tablet_temple.webp"),
]

REGEX_MAPS = [
    ("挑高換界石掉落 ≥120%（招募前哨／雙王必挑）", "換界石掉落.*(1[2-9][0-9])", "打國戰招募前哨必挑 ≥130%＋放滿 3 碑牌才招滿 1,000 兵！", "./icons/waystone.webp"),
    ("挑高物品稀有度 ≥40%", "物品稀有度.*([4-9][0-9]|[1-9][0-9]{2})", "把 4 改成 3 就能放寬到 ≥30%。", "./icons/waystone.webp"),
    ("挑高怪物效能 ≥30%", "怪物效能.*([3-9][0-9]|[1-9][0-9]{2})", "怪物效用越高越肥但也越硬，機體成形再挑高。", "./icons/waystone.webp"),
    ("挑指定階級地圖（T15 / 瓦出 T16）", "\"階級 15\"", "自然最高只掉 T15（Lv 79）；要拿 T16 需拿 6 詞稀有 T15 用瓦爾寶珠腐化（小機率 +1 階），改 16 即可找 T16。", "./icons/waystone.webp"),
    ("🏺 絲克瑪試煉 4 層聖物篩選（先衝 75% 榮譽抗性）", "榮譽抗性|最大榮譽|移動速度|商人|頭目|揭露", "跑第 3／4 昇華必備：優先把「榮譽抗性」湊滿 75%，剩下格子補最大榮譽、移速、商人選項與揭露房間！", "./icons/orb_alchemy.webp"),
]

TRADE2_BASE = "https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/"

SQUIRE_GEAR = [
    {
        "stage": "p0",
        "badge": "中期 P0 傷害首選",
        "badgeClass": "hot",
        "name": "帝國之劍（高三元素・低攻速高單下）",
        "icon": "./icons/gear_imperial_sword.webp",
        "slot": "玩家武器組 II 主手",
        "priceHint": "約 10–19C（~0.5–1D，CP 值最高！）",
        "filters": ["基底集結 12%", "元素 DPS ≥ 380", "攻速 ≤ 1.55（防灌水）", "Available"],
        "higherBetter": "單下總傷害（把面板物理＋火＋冰＋電加起來比，攻速越慢單下傷越高、侍從吃越多！） ＞ 未汙染 0 洞／0 品質（買回自己敲 20%＋打洞插高階暴風符文）。",
        "note": "🔥 78 級進異界後的頭號增傷升級！純高物理劍被別的流派炒貴，三元素點傷便宜又強，侍從全吃元素武裝與降抗。",
        "searchId": "H4sIAL09M2sC_1WO0QqCUAyGXyV2LaLmifQNuu4yQlYuGJyjR51WyHn3llTYdjH4_u3_N8MgKOMA5QytF24bKAEnZIsXSxAikKcnZQfnqWe0m-O97WuI4MZWqF8OqRvZO2qkWsG1XvtlOlb37T5RV_wQfECZxsYErWj5Rflp_qZi8xelAteK2XnLV5b4fVDlabEzmcmTQncntCP9wtIshLP2C3YJKDXnAAAA",
    },
    {
        "stage": "p0",
        "badge": "中期 P0 1D 頂檔",
        "badgeClass": "hot",
        "name": "帝國之劍（全高單下總傷・物元通吃）",
        "icon": "./icons/gear_imperial_sword.webp",
        "slot": "玩家武器組 II 主手",
        "priceHint": "約 1D（18–25C，保證單下 ≥355+）",
        "filters": ["基底集結 12%", "總 DPS ≥ 550", "攻速 ≤ 1.55", "Available"],
        "higherBetter": "物理＋三元素單下平均總傷（攻速鎖在 1.55 以下＝每把都是實打實高單下傷！） ＞ 未打洞／未敲質（物理＋電混傷敲 20% 品質＋插高階暴風符文再多 +22 DPS）。",
        "note": "預算夠直接花 ~1D 拿下這檔主手，給侍從的基礎點傷直接比過渡武器多 +60%+！",
        "searchId": "H4sIAL09M2sC_1WO0QqCUAyGXyV2LaLiCfQNuu4yRFYuGJyjJ92xQs67t6TCtouNb_v3b4FJUMIE9QKDFx56qAFnZItnSxATkKcnZQfnaWS0u-N9GDtI4MpWaFyFdAvsHfXSbuCm7fxaHOtxYzI9ih-CD6jz1JiokayvKD8tX1Ps_5x0wJ1idt7yhSV9C9oyr_amMGVW6e6MNtDPLC9ibDRfFPT-WOYAAAA",
    },
    {
        "stage": "p0",
        "badge": "中期 P0 補血混抗",
        "badgeClass": "hot",
        "name": "2 護符槽・高血混抗腰帶（三抗滿免鎖抗！）",
        "icon": "./icons/gear_belt.webp",
        "slot": "玩家腰帶",
        "priceHint": "約 3–6C（衝高血＋混抗最省）",
        "filters": ["護符槽 ≥ 2", "生命 ≥ 100", "力量 ≥ 25", "混抗 ≥ 20%", "Available"],
        "higherBetter": "最大生命（120+ 同時直接放大聖焰連結火點！） ＞ 混沌抗性（拉高紅圖混沌生存） ＞ 力量（30+） ＞ 護甲。",
        "note": "只要三元素抗性已溢滿，腰帶完全不必鎖火冰電抗，專買高血＋高混抗＋2～3 護符槽最便宜又強！",
        "searchId": "H4sIAMw4M2sC_3WOXQ6CMBCE77LPhkD5UbiKMaTAqk1WinQhGsLdXdDEGmL6sO12vpmZwLHmwUExge3Y2BYK0KM2pCtCmHdwNsTYrwJ-dlh6b-9aa8aL7Z-_PnWNzsk2qJAY5lnserz_saCRlnHTDygOal7VSzn5PL6zF8u2Aa-TfJhG1ubWkakNBwtQRkmUqVzluRLtqGnA1dhIJ_HdfRh8-Ews8jjZh0m8YaIw_FKdw6GxwXuUbFlT6bjH9sLXbVr6L07qxckhU2m-hSTtJOcF-5mSuJsBAAA",
    },
    {
        "stage": "p0",
        "badge": "Lv 90 P0 換右戒",
        "badgeClass": "p1",
        "name": "高血力量・高冰混抗戒指（補血補混抗首選）",
        "icon": "./icons/gear_kulemak.webp",
        "slot": "玩家右戒（Ring 2）",
        "priceHint": "約 10–30C（依冰抗門檻微調）",
        "filters": ["生命 ≥ 90", "力量 ≥ 25", "冰抗 ≥ 25%（缺冰抗拉高到 63%+）", "混抗 ≥ 18%", "Available"],
        "higherBetter": "最大生命（110+） ＞ 混沌抗性（25%+ 直接衝滿 75% 混抗！） ＞ 力量（30+） ＞ 冰冷抗性（換前先看自身未插旗冰溢抗，確保不掉出 75%）。",
        "note": "淘汰 0 血 0 混抗過渡戒的第一首選，一口氣同時補齊生命、力量與滿混抗。",
        "searchId": "H4sIAEY-M2sC_32O0W7DIAxF_8XPU9SRdA35lWlCjLgpkgcZOFGrin-fk-4hVdWKB4Ptc7hXyGx5ytBdIY7sY4AO7Gw92W9CKG9w9MSY1gW-jGg2783VWcYhpsu9xznMWbpV8mGAUkSX8PeJgmZayo89Q9eqsm4v4WT4eft7UYYeNplk4Htp43kk7zxXC2BqpXXdHHZNLbuzpQlXsZdMeifaf2jMOPWxuhXDkS2ZzAnDwKcHUO1fgy5SbxJmLwmCw5f8fVqlVd20H2qvH6D3tpQvOX8YeCotpgEAAA",
    },
    {
        "stage": "p0",
        "badge": "中期 P0 項鍊平替 A",
        "badgeClass": "p1",
        "name": "高血＋高力＋精魂 黃項鍊（免降光環！）",
        "icon": "./icons/gear_astramentis.webp",
        "slot": "玩家項鍊（55D 均衡之符前最強平替）",
        "priceHint": "約 5–15C（二選一：偏精魂光環版）",
        "filters": ["生命 ≥ 90", "總力量 ≥ 45", "精魂 ≥ 30", "Available"],
        "higherBetter": "總力量（55+ 或力量＋全能力） ＞ 最大生命（100+ 放大聖焰） ＞ 精魂（30+ 方便全開活力 II＋清晰 II）。",
        "note": "均衡之符實價 55D 前先用高血力黃項鍊過渡；解鎖凋萎敗柳後塗「群體癲狂」或「重度飲用者」（天賦已點遠距關係勿重塗）。",
        "searchId": "H4sIAEY-M2sC_3WOUQ6CQAxE79JvQxBQhKsYQypU3aSwyBYCMdzdgiaixOxHt-3M6zzACUrrIH2ArcXYClLADg3jmQnGDVwMCzWzQIaaskW_-OYodLXN8M3Jc3JOpx6WLZPAOCqwofsfCHc8lRJ7SA_BOKuneLo8vq5P0KqARSpdmELH1NdsciPeZMjCIEnCKPajULUdcksz2GiqxFfs21Q7agvrvUomVpAzJw1VV7mtjNHuY_y5lhy2QeTH8X5lCvXaSd8TbTIcSGgBAAA",
    },
    {
        "stage": "p0",
        "badge": "中期 P0 項鍊平替 B",
        "badgeClass": "p1",
        "name": "高血＋高力＋混抗 血石項鍊（衝滿混抗版）",
        "icon": "./icons/gear_astramentis.webp",
        "slot": "玩家項鍊（55D 均衡之符前最強平替）",
        "priceHint": "約 5–15C（二選一：偏高血混抗坦度版）",
        "filters": ["生命 ≥ 90", "總力量 ≥ 45", "混抗 ≥ 18%", "Available"],
        "higherBetter": "總力量／全能力 ＞ 最大生命（血石基底再送 +40 血） ＞ 混沌抗性（25%+，配腰帶＋右戒直衝 75% 混抗！）。",
        "note": "搭配高精魂時序權杖（瞬息）時完全不缺精魂，直接用血石＋混抗衝最高坦度與聖焰火點。",
        "searchId": "H4sIAEY-M2sC_3WO0Q6CMAxF_6XPhuhAZfyKMaRC1SWVIStEY_bvFjQRY8weurb3nt4HBEHpAxQP8K0430ABOKBjPDBBXMDRsVA3CeTeUjnrZ98KhU6-u39zqopC0GmCl55JIEYFdnT9A-GBx3LBGxS5iZN6jKfL3ev6CG1qmKXShat1TLeWXeUkGQ1laqxNs-0yS1U7IPc0gZ2mskvFvk1toL72yauU4gW5DNJRc5LzjzFbf4zf14w1aZZvzNr-mFZ5jHt9T7qY2eZoAQAA",
    },
    {
        "stage": "p1",
        "badge": "惡魔貓同款輔助",
        "badgeClass": "p2",
        "name": "岡姆的癲狂（Kaom's Madness・血裔輔助）",
        "icon": "./icons/skill_shattering_palm.webp",
        "slot": "裂地斬輔助寶石",
        "priceHint": "血裔輔助（預算緊先用 0 成本「地層動盪」+2 條）",
        "filters": ["Kaom's Madness", "Available"],
        "higherBetter": "固定詞綴：裂地斬額外 +3 條裂隙（揮 1 下直接鋪 4 條！）且 -30% 範圍讓埋藏之刃更集中疊在王腳下一起爆！",
        "note": "⚡ 惡魔貓本尊 Lv 97 裂地斬專用核心輔助；還沒買之前先插紅色輔助「地層動盪」（+2 條變 3 條）就立刻超有感。",
        "searchId": "H4sIAEWiM2sC_6tWKi5JLCktVrKqVsovKMnMz1OyUkosS8zMSUzKSVWq1VEqqSxIBYp5J-bnqhcr-Cam5KUWFyvVAgDlqCFiOQAAAA",
    },
    {
        "stage": "p1",
        "badge": "核心藍寶石（2 洞標配）",
        "badgeClass": "p2",
        "name": "存在範圍＋召喚攻施速 藍寶石珠寶",
        "icon": "./icons/gear_jewel.webp",
        "slot": "玩家天賦珠寶洞（對標惡魔貓 Lv 97 雙洞配置）",
        "priceHint": "約 2–10C 起",
        "filters": ["存在範圍 ≥ 16%", "召喚物攻施速 ≥ 3%", "Available"],
        "higherBetter": "存在範圍（20–24% T1 最優先，防止侍從飛遠斷集結劍與聖焰！） ＞ 召喚物攻擊和施法速度（4%） ＞ 召喚物抗性／生命回復。",
        "note": "惡魔貓 Lv 97 也只開 2 顆珠寶洞！已插滿 2 顆存在範圍＋4% 召速後，不需花 5+ 點硬繞第 3 洞，天賦留給高 CP 核心群（水晶化免疫／心心向榮／寶石愛好者）。",
        "searchId": "H4sIAAAAAAACCm2N3Q6CMAyF36XXxDARN3kVQ8iEamomI1BQQvbudniD0famP-d8Z4GBLY8DFAv4jsm3UICdLDl7cQghgSs5xn4V8Nxhtdk3Y20Zb76fvzh3fKKDIJWsMaI8fygxpG1gQ5cHNXLGV-eoJt5FQ6VSZbQxey3SyboRI_9BAldHof71ZOlJ5drk6eHHlIVQSr8BqbaOrvUAAAA",
    },
    {
        "stage": "p1",
        "badge": "撿漏備案主手",
        "badgeClass": "p2",
        "name": "帝國之劍（平替三元素・300+ 元素 DPS）",
        "icon": "./icons/gear_imperial_sword.webp",
        "slot": "玩家武器組 II 主手（貨多便宜備案）",
        "priceHint": "約 3–10C 撿漏用",
        "filters": ["基底集結 12%", "元素 DPS ≥ 300", "攻速 ≤ 1.55", "Available"],
        "higherBetter": "面板物理＋火＋冰＋電單下總傷越高越好；若上面 380+/550+ 檔剛好缺貨或爆預算，點這條立刻出大量便宜高單下元素劍。",
        "note": "記得買未汙染的，自己敲 20% 品質＋打洞插高階暴風符文。",
        "searchId": "H4sIAL09M2sC_1WO0QqCUAyGXyV2LaLmCfQNuu4yQlYuGJyjp-O0Qs67t6TCtovB92__vxkGQRkHqGfovXDfQQ04IVs8W4KYgDw9Kds7T4HRbg73PrSQwJWtUFgO6Tayd9RJs4JrvfXLdKzu2yxTV_wQfECdp8ZErWT5Rflx_qZi9xelAreK2XnLF5b0fdCUebUzhSmzSncntCP9wvIixpP2CzY-6znnAAAA",
    },
    {
        "stage": "p2",
        "badge": "大後期胸甲畢業",
        "badgeClass": "p3",
        "name": "殞落之形（The Fallen Formation）",
        "icon": "./icons/gear_fallen_formation.webp",
        "slot": "玩家胸甲",
        "priceHint": "目前 1.0 實價約 26–38D（或 T1 國戰城堡自刷）",
        "filters": ["友方獲得主手武器傷害 ≥ 13%", "Available"],
        "higherBetter": "友方獲得主手武器傷害（必追 14–15% 頂 roll，配合帝國劍共分 27% 單下傷！） ＞ 插槽孔數 ＞ 護甲／閃避基底高。",
        "note": "自帶 +60 精魂常駐三鬥旗（戰爭＋反抗＋恐懼之旗）；⚠️ 買到這件後再把天賦「霸體」點回來啟動萬甲聯動！",
        "searchId": "H4sIAAAAAAACCiWNQQrCQAxFr1KyLsLQorUH6AnciUi0EQOZmdKmRRnm7mYq2b28x0-wKOq6QJ8gTsoxQA-4IQs-hCDXENCTscubqgFFKFRDnD3uar3XFl8T6HcqHobR8ItFaf4_eDRMn0n4yXoowb3pjl3rzqfWmbuhrFT2Pdu4a3K-2f0ATstPAZkAAAA",
    },
    {
        "stage": "p2",
        "badge": "大後期項鍊畢業",
        "badgeClass": "p3",
        "name": "均衡之符（Astramentis）",
        "icon": "./icons/gear_astramentis.webp",
        "slot": "玩家項鍊",
        "priceHint": "目前 1.0 實價約 55D（遠程畢業目標）",
        "filters": ["全能力 ≥ 80", "Available"],
        "higherBetter": "全能力（越逼近 100 越好，每多 10 全能力把天賦敏智全釋放回力量！） ＞ 已打 20% 屬性催化劑品質。",
        "note": "⚠️ 絕不買已汙染無塗油！未汙染入手後塗「巨大追隨者」（+20% more 傷/血，解放侍從巨大召喚物洞）。",
        "searchId": "H4sIAAAAAAACCiWN0QqDMAxF_yXPMlYcTn3zO8YY2YwQiLXYKJPSf186yUs49x5ugqioW4Q-wRKUFw894I4s-BaCXIHHmYwNUVf7vHKE6i-Z80igRygx-tHwxKK0ngGPhukbhD-slyK8XH3vbs61dWPdHWWjMjuzbbbXnJ92P2-8-rmQAAAA",
    },
    {
        "stage": "p2",
        "badge": "大後期副手畢業",
        "badgeClass": "p3",
        "name": "時序權杖（Chronal Sceptre）",
        "icon": "./icons/gear_chronal_sceptre.webp",
        "slot": "玩家武器組 II 副手",
        "priceHint": "約 1–3D 起（內建 Lv 19 瞬息光環＋高存在範圍）",
        "filters": ["5 選 3（友傷≥60% / 友攻速≥14% / 友電冰點≥15 / 存在範圍≥30%）", "Available"],
        "higherBetter": "存在範圍（+70% 超省珠寶壓力！） ＞ 友方攻擊速度 ＞ 友方電／火／冰點傷 ＞ 精魂上限（+140 以上） ＞ 多孔插魔偶。",
        "note": "⚠️ 嚴禁買「雜響權杖」（召骷髏搶聖焰連結）；時序權杖自帶「瞬息」可順便掛活力 II＋清晰，光環最省精魂！",
        "searchId": "H4sIAAAAAAACCpXQQQ7CIBAF0KuYWTemUCjg1iO4NMZgxUiChbTTRtP07k41rtouDDv475OZAVq02LWwGyAm9LGGHdje-mAvwcGYAb6So7v9vYm1DZtD5RI2DrIPJHccfpEqdjXSQ29D56bCh6e2gjpuPqBrvmF_pah7puArj9up5MyU0VwqrcVMl_k4ZsvIGG0kK9QcMbGGuJZCSWbyBSTXkBb0lRK8_MOwnGkaiKv5PmiiE503KgEzjXoBAAA",
    },
    {
        "stage": "p2",
        "badge": "大後期坦度戒畢業",
        "badgeClass": "p3",
        "name": "骷髏馬克的掌握（Grip of Kulemak）",
        "icon": "./icons/gear_kulemak.webp",
        "slot": "玩家戒指（配殞落之形＋霸體）",
        "priceHint": "視詞綴組合（後期坦度線）",
        "filters": ["傷害由魔力扣除 ≥ 10%", "3 選 1（護甲套元素 / 友方混抗 / 攻速）", "Available"],
        "higherBetter": "生命所受傷害由魔力扣除（頂 14%） ＞ 護甲套用元素傷 ＞ 友方混沌抗性／攻速；⚠️ 別花大錢追「%力量」。",
        "note": "戴雙戒會縮存在範圍，需用高存在範圍藍寶石拉回；走打寶線則改戴雙 T1 稀有度＋力＋混抗黃戒。",
        "searchId": "H4sIAAAAAAACCpWPTQqDMBCFryKzlmL-1HqBLnqEIiXVCEOjCZpIi-TujS10o1C6ffO-9zELTE46P0G1gLEOzQAVyFmiljetIKQwyF7F7DSiTUyXnL1WvbxD-gYjd1nAPe1akUMb4w61U-PngG2M1cNqbNAdVuDKRclZKY5FrM5Se7Wae4xakoVQh_Q71xg_uG0r_FQwltOS0CJnu450FyI844TxnNA_IMazklIqmNhAYn2mDi8LrqliYAEAAA",
    },
]

catalog_json = json.dumps(CATALOG, ensure_ascii=False)
atlas_json = json.dumps({"nodes": svg_nodes, "edges": svg_edges, "bounds": bounds}, ensure_ascii=False)
regex_daily_self_json = json.dumps(REGEX_DAILY_SELF, ensure_ascii=False)
regex_tablets_json = json.dumps(REGEX_TABLETS, ensure_ascii=False)
regex_maps_json = json.dumps(REGEX_MAPS, ensure_ascii=False)
squire_gear_json = json.dumps(SQUIRE_GEAR, ensure_ascii=False)

HTML = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#0b0d12">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="PoE2 1.0 攻略">
<meta name="description" content="流亡黯道 2 (PoE2) 1.0 瓦爾克拉斯征服者開源互動攻略：0→75 主輿圖天賦路線、30 顆多選節點 1/2/3 編號直顯、倉庫正則一鍵複製、惡魔貓 15 倍粉碎掌侍從指南。">
<meta property="og:type" content="website">
<meta property="og:title" content="PoE2 1.0 瓦爾克拉斯征服者｜互動輿圖 0→75 與流派攻略手冊">
<meta property="og:description" content="開源繁體中文互動攻略：主輿圖 0→75 SVG 路線直顯多選 1/2/3 編號、燃燒豐碑解鎖指引、倉庫正則一鍵複製、惡魔貓侍從流派配裝與手法。">
<link rel="manifest" href="./manifest.json">
<link rel="apple-touch-icon" href="./apple-touch-icon.png">
<link rel="icon" type="image/png" href="./apple-touch-icon.png">
<title>PoE2 1.0 瓦爾克拉斯征服者｜互動輿圖 0→75 與流派攻略手冊</title>
<style>
  :root {{
    --bg: #0b0d12;
    --bg-elev: #131720;
    --bg-card: #181d29;
    --bg-hover: #212838;
    --border: #2a3245;
    --border-gold: rgba(212, 168, 83, 0.45);
    --text: #e8ecf4;
    --muted: #98a4bc;
    --gold: #e5bd6c;
    --gold-dim: #b48a3e;
    --emerald: #34d399;
    --purple: #b794f4;
    --crimson: #f87171;
    --sky: #60a5fa;
    --p1: #f59e0b;
    --p2: #10b981;
    --p3: #a855f7;
    --p4: #64748b;
    --radius: 12px;
  }}
  * {{ box-sizing: border-box; }}
  html {{
    font-size: 19px;
  }}
  @media (max-width: 680px) {{
    html {{ font-size: 17px; }}
  }}
  html[data-fs="md"] {{ font-size: 16px; }}
  html[data-fs="lg"] {{ font-size: 19px; }}
  html[data-fs="xl"] {{ font-size: 22px; }}
  @media (max-width: 680px) {{
    html[data-fs="md"] {{ font-size: 15px; }}
    html[data-fs="lg"] {{ font-size: 17px; }}
    html[data-fs="xl"] {{ font-size: 20px; }}
  }}
  html, body {{
    margin: 0; padding: 0;
    background: var(--bg);
    color: var(--text);
    font-family: "Microsoft JhengHei", "Noto Sans TC", "PingFang TC", system-ui, sans-serif;
    line-height: 1.65;
    -webkit-font-smoothing: antialiased;
  }}
  body {{ font-size: 1rem; }}
  a {{ color: var(--gold); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}

  /* Top Context Selector (scrolls cleanly on mobile) + Sticky Tabs */
  .context-bar {{
    background: #0e1118;
    border-bottom: 1px solid var(--border);
  }}
  .context-inner {{
    max-width: 1280px; margin: 0 auto;
    padding: 9px 16px;
  }}
  .topbar {{
    position: sticky; top: 0; z-index: 40;
    background: rgba(11, 13, 18, 0.96);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
  }}
  .topbar-inner {{
    max-width: 1280px; margin: 0 auto;
    padding: 10px 16px 9px;
  }}

  /* 3-Tier Context Bar: Game > Season > Build */
  .hierarchy-bar {{
    display: flex; align-items: center; gap: 8px;
    flex-wrap: wrap;
  }}
  .tier-box {{
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 5px 10px;
  }}
  .tier-box.game {{ border-color: rgba(96, 165, 250, 0.45); }}
  .tier-box.season {{ border-color: rgba(229, 189, 108, 0.5); }}
  .tier-box.build {{ border-color: rgba(183, 148, 244, 0.5); }}
  .tier-label {{
    font-size: 0.78rem; font-weight: 800; color: var(--muted);
    letter-spacing: 0.4px; white-space: nowrap;
  }}
  .tier-select {{
    background: transparent; color: var(--text);
    border: none; outline: none;
    font-size: 0.88rem; font-weight: 800; font-family: inherit;
    cursor: pointer; max-width: 240px;
  }}
  .tier-select option {{ background: #141925; color: var(--text); }}
  .tier-sep {{ color: #4b5568; font-weight: 800; font-size: 0.9rem; }}
  .fs-group {{
    margin-left: auto;
    display: inline-flex; align-items: center; gap: 4px;
    background: var(--bg-elev); border: 1px solid var(--border);
    border-radius: 9px; padding: 3px 6px;
  }}
  .fs-label {{ font-size: 0.76rem; font-weight: 800; color: var(--muted); margin-right: 2px; white-space: nowrap; }}
  .fs-btn {{
    background: transparent; color: var(--muted);
    border: 1px solid transparent; border-radius: 6px;
    padding: 3px 8px; font-size: 0.78rem; font-weight: 800;
    cursor: pointer; font-family: inherit;
  }}
  .fs-btn:hover {{ color: var(--text); }}
  .fs-btn.active {{
    background: rgba(229, 189, 108, 0.2);
    color: var(--gold); border-color: var(--gold-dim);
  }}
  .updated-tag {{
    font-size: 0.78rem; color: var(--muted);
    white-space: nowrap;
  }}
  @media (max-width: 680px) {{
    .updated-tag {{ display: none; }}
    .tier-sep {{ display: none; }}
    .hierarchy-bar {{ gap: 6px; }}
    .tier-box {{ flex: 1 1 auto; min-width: 0; padding: 5px 8px; }}
    .tier-select {{ width: 100%; max-width: none; font-size: 0.86rem; }}
    .fs-group {{ margin-left: 0; }}
  }}

  /* Primary 3-Scope Tabs: 遊戲 | 賽季 | 流派 */
  .scope-tabs {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
  }}
  .scope-btn {{
    display: flex; align-items: center; justify-content: center; gap: 7px;
    background: var(--bg-elev); color: var(--muted);
    border: 1px solid var(--border); border-radius: 10px;
    padding: 9px 12px; font-size: 0.96rem; font-weight: 800;
    cursor: pointer; transition: all .15s ease; font-family: inherit;
  }}
  .scope-btn:hover {{ background: var(--bg-hover); color: var(--text); }}
  .scope-btn .sub-hint {{ font-size: 0.78rem; font-weight: 700; opacity: 0.85; }}
  @media (max-width: 520px) {{
    .scope-btn {{ padding: 8px 6px; font-size: 0.92rem; }}
    .scope-btn .sub-hint {{ display: none; }}
  }}
  .scope-btn[data-scope="game"].active {{
    background: rgba(96, 165, 250, 0.16); color: #93c5fd; border-color: rgba(96, 165, 250, 0.6);
  }}
  .scope-btn[data-scope="season"].active {{
    background: rgba(229, 189, 108, 0.18); color: var(--gold); border-color: var(--gold-dim);
  }}
  .scope-btn[data-scope="build"].active {{
    background: rgba(183, 148, 244, 0.18); color: #d8b4fe; border-color: rgba(183, 148, 244, 0.6);
  }}

  /* Secondary Sub-Tabs inside active scope */
  .subtabs-wrap {{
    display: flex; gap: 7px; margin-top: 9px;
    overflow-x: auto; scrollbar-width: none; padding-bottom: 2px;
  }}
  .subtabs-wrap::-webkit-scrollbar {{ display: none; }}
  .sub-btn {{
    flex: 0 0 auto;
    background: transparent; color: var(--muted);
    border: 1px solid var(--border); border-radius: 999px;
    padding: 6px 14px; font-size: 0.88rem; font-weight: 700;
    cursor: pointer; transition: all .15s; font-family: inherit;
    white-space: nowrap;
  }}
  .sub-btn:hover {{ color: var(--text); border-color: #46526d; }}
  .sub-btn.active {{
    background: #232b3e; color: #fff; border-color: var(--gold-dim);
  }}

  /* Main Container */
  .wrap {{
    max-width: 1280px; margin: 0 auto;
    padding: 16px 16px 76px;
  }}
  .view {{ display: none; }}
  .view.active {{ display: block; }}

  /* Cards & Grids */
  .card {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
    margin-bottom: 15px;
  }}
  .card.gold {{ border-color: var(--border-gold); background: linear-gradient(180deg, rgba(229,189,108,0.06), var(--bg-card) 55%); }}
  .card.sky {{ border-color: rgba(96,165,250,0.4); background: linear-gradient(180deg, rgba(96,165,250,0.06), var(--bg-card) 55%); }}
  .card.purple {{ border-color: rgba(183,148,244,0.45); background: linear-gradient(180deg, rgba(183,148,244,0.07), var(--bg-card) 55%); }}
  .card.danger {{ border-color: rgba(248,113,113,0.4); background: linear-gradient(180deg, rgba(248,113,113,0.06), var(--bg-card) 55%); }}
  .card h2 {{
    margin: 0 0 12px; font-size: 1.2rem; color: var(--gold);
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
  }}
  .card.sky h2 {{ color: #93c5fd; }}
  .card.purple h2 {{ color: #d8b4fe; }}
  .card.danger h2 {{ color: #fca5a5; }}
  .card h3 {{ margin: 14px 0 8px; font-size: 1.05rem; color: #f3f4f6; }}
  .muted {{ color: var(--muted); font-size: 0.9rem; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px; }}

  .pill-row {{ display: flex; flex-wrap: wrap; gap: 7px; margin: 9px 0; }}
  .tag {{
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 0.82rem; font-weight: 700; padding: 4px 10px;
    border-radius: 999px; border: 1px solid var(--border); background: var(--bg-elev);
  }}
  .tag.p1 {{ border-color: rgba(245,158,11,0.5); color: #fbbf24; background: rgba(245,158,11,0.12); }}
  .tag.p2 {{ border-color: rgba(16,185,129,0.5); color: #34d399; background: rgba(16,185,129,0.12); }}
  .tag.p3 {{ border-color: rgba(168,85,247,0.5); color: #c084fc; background: rgba(168,85,247,0.12); }}
  .tag.p4 {{ border-color: rgba(100,116,139,0.5); color: #cbd5e1; background: rgba(100,116,139,0.12); }}
  .tag.hot {{ border-color: rgba(248,113,113,0.5); color: #fca5a5; background: rgba(248,113,113,0.12); }}

  /* Progress Bar */
  .prog-wrap {{
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    background: var(--bg-elev); border: 1px solid var(--border);
    border-radius: 10px; padding: 11px 14px; margin-bottom: 14px;
  }}
  .prog-bar-bg {{
    flex: 1 1 160px; height: 11px; background: #0f131b;
    border-radius: 999px; overflow: hidden; border: 1px solid var(--border);
  }}
  .prog-bar-fill {{
    height: 100%; width: 0%;
    background: linear-gradient(90deg, var(--p1), var(--p2), var(--p3));
    transition: width .25s ease;
  }}
  .btn-sm {{
    background: var(--bg-card); color: var(--text);
    border: 1px solid var(--border); border-radius: 8px;
    padding: 6px 12px; font-size: 0.86rem; font-weight: 700;
    cursor: pointer; font-family: inherit;
  }}
  .btn-sm:hover {{ border-color: var(--gold-dim); color: var(--gold); }}
  .btn-sm.active {{ background: rgba(229,189,108,0.18); border-color: var(--gold); color: var(--gold); }}

  /* Interactive Atlas SVG Area */
  .atlas-layout {{
    display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(290px, 1fr);
    gap: 14px; align-items: start;
  }}
  .svg-box {{
    background: radial-gradient(circle at 50% 88%, #1d2233 0%, #0d1018 75%);
    border: 1px solid var(--border-gold);
    border-radius: var(--radius);
    padding: 10px 8px;
  }}
  .svg-toolbar {{
    display: flex; justify-content: space-between; align-items: center;
    flex-wrap: wrap; gap: 6px; margin-bottom: 8px;
  }}
  .svg-scroll {{
    width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch;
    border-radius: 8px;
  }}
  .svg-scroll svg {{ width: 100%; height: auto; display: block; max-height: 820px; user-select: none; }}
  .svg-scroll.zoomed svg {{ width: 700px; max-width: none; max-height: none; }}
  .atlas-node {{ cursor: pointer; }}
  .atlas-node:hover circle.ring {{ stroke: #fff !important; stroke-width: 34 !important; }}
  .node-label {{
    font-size: 34px; font-weight: 800; fill: #f8fafc;
    pointer-events: none;
  }}
  .node-label.long {{ font-size: 30px; }}
  .node-label.sub {{ font-size: 28px; font-weight: 900; fill: #cbd5e1; }}
  .node-label.sub.choice {{ fill: #34d399; }}
  .node-label.sub.core {{ fill: #fde68a; }}
  .node-label.done {{ fill: #6ee7b7; }}
  .node-label.sel {{ fill: #ffffff; }}
  .node-pill {{
    fill: rgba(9, 12, 18, 0.93);
    stroke: rgba(148, 163, 184, 0.34);
    stroke-width: 6px;
    pointer-events: none;
  }}
  .node-pill.multi {{ stroke: rgba(16, 185, 129, 0.65); }}
  .node-pill.sel {{ stroke: #e5bd6c; stroke-width: 10px; }}
  .node-pill.done {{ stroke: rgba(52, 211, 153, 0.65); }}
  .atlas-detail {{
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px;
    position: sticky; top: 105px;
  }}
  .detail-close {{ display: none; }}
  .drawer-backdrop {{
    display: none; position: fixed; inset: 0;
    background: rgba(0, 0, 0, 0.55); z-index: 70;
    backdrop-filter: blur(2px);
  }}
  .drawer-backdrop.open {{ display: block; }}
  @media (max-width: 880px) {{
    .atlas-layout {{ grid-template-columns: 1fr; }}
    .svg-scroll svg {{ max-height: none; }}
    .atlas-detail {{ position: static; }}
    .atlas-detail.mobile-open {{
      position: fixed; left: 0; right: 0; bottom: 0; top: auto;
      z-index: 80;
      max-height: 62vh; overflow-y: auto;
      border-radius: 18px 18px 0 0;
      border: 1px solid var(--gold-dim);
      border-bottom: none;
      background: #141926;
      padding: 16px 16px calc(20px + env(safe-area-inset-bottom));
      box-shadow: 0 -12px 36px rgba(0,0,0,0.8);
    }}
    .atlas-detail.mobile-open .detail-close {{
      display: inline-flex; align-items: center; justify-content: center;
      margin-left: auto;
      background: #232b3e; color: #f8fafc;
      border: 1px solid var(--border); border-radius: 8px;
      padding: 4px 10px; font-size: 13px; font-weight: 800; cursor: pointer;
    }}
  }}
  .detail-title {{ font-size: 1.15rem; font-weight: 800; color: var(--gold); margin: 0 0 8px; }}
  .detail-choice {{
    background: rgba(16,185,129,0.12);
    border: 1px solid rgba(16,185,129,0.45);
    color: #6ee7b7; border-radius: 8px; padding: 9px 12px;
    font-size: 0.92rem; font-weight: 700; margin: 9px 0;
  }}
  .detail-tip {{
    background: rgba(229,189,108,0.1);
    border-left: 3px solid var(--gold);
    padding: 9px 12px; border-radius: 4px;
    font-size: 0.92rem; margin: 9px 0;
  }}
  .detail-list {{ margin: 7px 0 0; padding-left: 20px; font-size: 0.92rem; color: #cbd5e1; }}
  .detail-list li {{ margin-bottom: 5px; }}

  /* Step Checklist */
  .step-controls {{ display: flex; gap: 7px; flex-wrap: wrap; margin-bottom: 12px; align-items: center; }}
  .search-input {{
    flex: 1 1 200px; background: var(--bg-elev); color: var(--text);
    border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 12px; font-size: 0.95rem; font-family: inherit;
  }}
  .search-input:focus {{ outline: none; border-color: var(--gold); }}
  .step-item {{
    display: flex; gap: 11px; align-items: flex-start;
    padding: 12px 14px; border-radius: 10px;
    background: var(--bg-elev); border: 1px solid var(--border);
    margin-bottom: 8px; cursor: pointer; transition: border-color .15s;
  }}
  .step-item:hover {{ border-color: var(--gold-dim); }}
  .step-item.done {{ opacity: 0.62; border-color: rgba(16,185,129,0.4); }}
  .step-item.done .step-name {{ text-decoration: line-through; color: var(--emerald); }}
  .step-chk {{ width: 22px; height: 22px; margin-top: 3px; accent-color: var(--emerald); flex: 0 0 auto; cursor: pointer; }}
  .step-num {{
    min-width: 32px; height: 28px; border-radius: 6px;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 0.84rem; font-weight: 800; color: #0b0d12; flex: 0 0 auto;
  }}
  .step-body {{ flex: 1; min-width: 0; }}
  .step-name {{ font-weight: 800; font-size: 1rem; color: #f8fafc; }}
  .step-choice {{ color: #6ee7b7; font-size: 0.88rem; font-weight: 700; margin-top: 3px; }}
  .step-tip {{ color: var(--muted); font-size: 0.88rem; margin-top: 3px; }}

  /* Regex Copy Cards */
  .regex-card {{
    background: var(--bg-elev); border: 1px solid var(--border);
    border-radius: 10px; padding: 14px; margin-bottom: 12px;
  }}
  .regex-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }}
  .regex-title {{ font-weight: 800; font-size: 0.98rem; color: var(--gold); }}
  .copy-btn {{
    background: linear-gradient(135deg, #d4a853, #b48a3e);
    color: #0b0d12; border: none; border-radius: 7px;
    padding: 7px 14px; font-size: 0.86rem; font-weight: 800;
    cursor: pointer; font-family: inherit;
  }}
  .copy-btn:hover {{ filter: brightness(1.1); }}
  .regex-code {{
    display: block; background: #0a0c10; color: #93c5fd;
    border: 1px solid #1f2738; border-radius: 7px;
    padding: 9px 12px; font-family: Consolas, "Cascadia Mono", monospace;
    font-size: 0.88rem; word-break: break-all; user-select: all;
  }}

  /* Tables & Lists */
  table {{ width: 100%; border-collapse: collapse; font-size: 0.94rem; margin-top: 8px; }}
  th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ color: var(--gold); font-weight: 800; background: rgba(255,255,255,0.02); white-space: nowrap; }}
  ul.clean, ol.clean {{ margin: 8px 0; padding-left: 22px; font-size: 0.96rem; }}
  ul.clean li, ol.clean li {{ margin-bottom: 7px; }}
  .kbd {{
    display: inline-block; padding: 2px 7px; font-size: 0.84rem; font-weight: 700;
    border-radius: 5px; background: #0f131b; border: 1px solid #384359;
    color: var(--gold); font-family: Consolas, monospace;
  }}
  .price {{ color: #fbbf24; font-weight: 800; }}
  .stat-bar {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 9px;
    margin: 9px 0 13px;
  }}
  .stat-cell {{
    background: var(--bg-elev); border: 1px solid var(--border);
    border-radius: 9px; padding: 10px 12px;
  }}
  .stat-k {{ font-size: 0.8rem; color: var(--muted); }}
  .stat-v {{ font-size: 1.05rem; font-weight: 800; color: #f8fafc; }}
  /* Trade2 Gear Recommendation Cards */
  .gear-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 14px; }}
  .gear-card {{
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 15px 16px;
    display: flex; flex-direction: column; gap: 9px;
    transition: border-color .15s ease;
  }}
  .gear-card:hover {{ border-color: var(--border-gold); }}
  .gear-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; flex-wrap: wrap; }}
  .gear-name {{ font-size: 1.04rem; font-weight: 800; color: #f8fafc; }}
  .gear-slot {{ font-size: 0.86rem; color: var(--muted); }}
  .gear-filters {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .gear-chip {{
    font-size: 0.82rem; font-weight: 700; padding: 3px 9px; border-radius: 6px;
    background: rgba(96, 165, 250, 0.12); border: 1px solid rgba(96, 165, 250, 0.35);
    color: #93c5fd;
  }}
  .gear-higher {{
    background: rgba(16, 185, 129, 0.11);
    border: 1px solid rgba(16, 185, 129, 0.4);
    border-radius: 8px; padding: 9px 11px;
    font-size: 0.9rem; color: #a7f3d0; line-height: 1.6;
  }}
  .gear-higher strong {{ color: #34d399; }}
  .gear-note {{ font-size: 0.88rem; color: var(--muted); }}
  .trade-btn {{
    margin-top: auto;
    display: flex; align-items: center; justify-content: center; gap: 6px;
    background: linear-gradient(135deg, #e5bd6c, #b48a3e);
    color: #0b0d12 !important; text-decoration: none !important;
    font-weight: 800; font-size: 0.94rem;
    padding: 10px 14px; border-radius: 8px;
    transition: filter .15s ease;
  }}
  .trade-btn:hover {{ filter: brightness(1.08); }}
  .daily-card {{
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.08), rgba(183, 148, 244, 0.08));
    border: 1px solid rgba(52, 211, 153, 0.45);
    border-radius: var(--radius);
    padding: 18px;
    margin-bottom: 15px;
  }}
  .daily-card h2 {{ margin: 0 0 10px; font-size: 1.2rem; color: #6ee7b7; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .daily-sec {{ margin-top: 12px; }}
  .daily-sec-title {{ font-size: 0.98rem; font-weight: 800; color: var(--gold); margin-bottom: 5px; }}
  .reminder-box {{
    background: rgba(229, 189, 108, 0.08);
    border: 1px solid var(--border-gold);
    border-radius: 9px; padding: 11px 14px;
    font-size: 0.92rem; color: #f1e5c8;
  }}
  .guide-steps {{
    margin: 0; padding-left: 22px;
    font-size: 0.96rem; color: #d8dee9; line-height: 1.75;
  }}
  .guide-steps li {{ margin-bottom: 6px; }}
  .guide-steps strong {{ color: #f8fafc; }}
  .guide-note {{
    margin-top: 10px; padding-top: 10px;
    border-top: 1px solid #232a3a;
    font-size: 0.9rem; color: var(--muted);
  }}

  /* Official PoE2 Icon Components (Clean Dark Minimal) */
  .poe-ic {{
    width: 24px; height: 24px;
    object-fit: contain; vertical-align: -5px;
    margin-right: 5px; flex: 0 0 auto;
  }}
  .poe-ic.md {{ width: 32px; height: 32px; vertical-align: -8px; }}
  .poe-slot {{
    width: 52px; height: 52px; flex: 0 0 52px;
    border-radius: 9px;
    background: #0d1018;
    border: 1px solid #2c3549;
    display: flex; align-items: center; justify-content: center;
    padding: 4px; overflow: hidden;
  }}
  .poe-slot img {{ width: 100%; height: 100%; object-fit: contain; display: block; }}
  .poe-slot.sm {{ width: 38px; height: 38px; flex: 0 0 38px; border-radius: 7px; padding: 3px; }}
  .poe-slot.hl {{ border-color: var(--gold-dim); background: #1a1610; }}
  .poe-slot.warn {{ border-color: rgba(248,113,113,0.55); background: #1b1214; }}
  .icon-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 10px; margin: 11px 0 13px;
  }}
  .icon-item {{
    display: flex; align-items: center; gap: 11px;
    background: #0f131c; border: 1px solid #232b3c;
    border-radius: 10px; padding: 11px 13px;
  }}
  .icon-item.hl {{ border-color: var(--border-gold); background: #16140f; }}
  .icon-item.warn {{ border-color: rgba(248,113,113,0.4); }}
  .icon-meta {{ min-width: 0; flex: 1; }}
  .icon-title {{ font-size: 0.96rem; font-weight: 800; color: #f8fafc; line-height: 1.35; }}
  .icon-item.hl .icon-title {{ color: var(--gold); }}
  .icon-desc {{ font-size: 0.88rem; color: var(--muted); line-height: 1.5; margin-top: 3px; }}
  .biome-strip {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 9px; margin: 11px 0 13px;
  }}
  .biome-chip {{
    display: flex; align-items: center; gap: 9px;
    background: #0f131c; border: 1px solid #232b3c;
    border-radius: 9px; padding: 9px 10px;
  }}
  .biome-chip.hl {{ border-color: var(--gold); background: #19150d; }}
  .recipe-strip {{
    display: flex; align-items: center; flex-wrap: wrap; gap: 9px;
    background: #0e1118; border: 1px solid #242b3b;
    border-radius: 10px; padding: 11px 13px; margin: 9px 0 13px;
  }}
  .recipe-unit {{
    display: inline-flex; align-items: center; gap: 7px;
    background: #151a26; border: 1px solid #2a3347;
    border-radius: 8px; padding: 6px 11px; font-size: 0.9rem; font-weight: 700; color: #f1f5f9;
  }}
  .recipe-unit.hl {{ border-color: var(--gold-dim); color: #fde68a; background: #1c170f; }}
  .recipe-unit img {{ width: 28px; height: 28px; object-fit: contain; }}
  .recipe-op {{ font-weight: 900; color: var(--gold); font-size: 1.05rem; }}
  .gear-head-row {{ display: flex; align-items: center; gap: 11px; flex: 1; min-width: 0; }}
  .atlas-ic-round {{
    width: 38px; height: 38px; flex: 0 0 38px;
    border-radius: 50%; background: #0c0f16; border: 1.5px solid #334155;
    padding: 3px; object-fit: contain;
  }}

  /* Toast */
  #toast {{
    position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%) translateY(20px);
    background: #10b981; color: #042f2e; font-weight: 800; font-size: 0.92rem;
    padding: 10px 20px; border-radius: 999px; opacity: 0; pointer-events: none;
    transition: all .2s ease; z-index: 99; box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  }}
  #toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}
</style>
</head>
<body>

<div class="context-bar">
  <div class="context-inner">
    <!-- 3-Tier Selector: Game > Season > Build -->
    <div class="hierarchy-bar">
      <div class="tier-box game">
        <span class="tier-label">🎮 遊戲</span>
        <select id="selGame" class="tier-select" aria-label="選擇遊戲"></select>
      </div>
      <span class="tier-sep">›</span>
      <div class="tier-box season">
        <span class="tier-label">🗓️ 賽季</span>
        <select id="selSeason" class="tier-select" aria-label="選擇賽季"></select>
      </div>
      <span class="tier-sep">›</span>
      <div class="tier-box build">
        <span class="tier-label">⚔️ 流派</span>
        <select id="selBuild" class="tier-select" aria-label="選擇流派"></select>
      </div>
      <div class="fs-group" role="group" aria-label="字體大小">
        <span class="fs-label">字體</span>
        <button class="fs-btn" data-fs="md" onclick="setFontScale('md')">中</button>
        <button class="fs-btn active" data-fs="lg" onclick="setFontScale('lg')">大</button>
        <button class="fs-btn" data-fs="xl" onclick="setFontScale('xl')">特大</button>
      </div>
      <a class="btn-sm" href="https://github.com/crazydb911/poe2-guide" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;gap:5px;text-decoration:none;border-color:rgba(229,189,108,0.45);color:#fde68a;">⭐ GitHub 開源</a>
      <span class="updated-tag" id="updatedTag">更新：2026-12-31</span>
    </div>
  </div>
</div>

<header class="topbar">
  <div class="topbar-inner">
    <!-- Primary 3 Scopes -->
    <nav class="scope-tabs" id="scopeNav">
      <button class="scope-btn" data-scope="game">🎮 遊戲 <span class="sub-hint">基礎＆工具</span></button>
      <button class="scope-btn active" data-scope="season">🗓️ 賽季 <span class="sub-hint">1.0.1 輿圖＆刷錢</span></button>
      <button class="scope-btn" data-scope="build">⚔️ 流派 <span class="sub-hint">侍從配裝＆手法</span></button>
    </nav>

    <!-- Sub-tabs dynamically rendered per scope -->
    <div class="subtabs-wrap" id="subNav"></div>
  </div>
</header>

<main class="wrap">

<!-- ========================================================= -->
<!-- SCOPE 1: 🎮 遊戲（PoE2 跨賽季通用基礎、工具、一鍵正則）       -->
<!-- ========================================================= -->

<section class="view" id="view-game-basics">
  <!-- 1. Delirium & Anoint Official Icons -->
  <div class="card" id="diag-anoint">
    <h2><img class="poe-ic md" src="./icons/delirium_mirror.webp" alt="">1. 譫妄＆解鎖項鍊塗油（官方圖示對照）</h2>
    <div class="icon-grid">
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_delirium.webp" alt="譫妄圖示"></div>
        <div class="icon-meta">
          <div class="icon-title">大地圖「譫妄」圖示</div>
          <div class="icon-desc">挑同時有這顆＋頭目的低階圖（T1–T5 也行）；找不到就直接塞 1 顆譫妄碑牌。</div>
        </div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_boss.webp" alt="頭目圖示"></div>
        <div class="icon-meta">
          <div class="icon-title">大地圖「頭目」圖示</div>
          <div class="icon-desc">這張圖有地圖王，必掉換界石，也是計算「譫妄 5 王」的目標。</div>
        </div>
      </div>
      <div class="icon-item hl">
        <div class="poe-slot hl"><img src="./icons/delirium_mirror.webp" alt="譫妄黑鏡"></div>
        <div class="icon-meta">
          <div class="icon-title">起點「譫妄黑鏡」（先別踩！）</div>
          <div class="icon-desc">進圖先繞過去、清怪走到王房踩亮檢查點 → 傳回入口撞開黑鏡起霧 → 傳回王房趁霧還在殺王（+1/5）。</div>
        </div>
      </div>
      <div class="icon-item hl">
        <div class="poe-slot hl"><img src="./icons/delirium_decanter.webp" alt="瘋狂醒酒器"></div>
        <div class="icon-meta">
          <div class="icon-title">瘋狂醒酒器（塗項鍊用）</div>
          <div class="icon-desc">滿 5/5 後回西南方「凋萎敗柳」找長老馬多克斯解鎖，在這裡把 3 顆情緒塗上項鍊。</div>
        </div>
      </div>
      <div class="icon-item warn">
        <div class="poe-slot warn"><img src="./icons/delirium_boss_final.webp" alt="黑羽大鏡"></div>
        <div class="icon-meta">
          <div class="icon-title">黑羽大鏡（尾王入口・別點錯）</div>
          <div class="icon-desc">凋萎敗柳樹旁飄浮的大鏡子是打譫妄尾王用的，不是塗油機！</div>
        </div>
      </div>
    </div>
    <div class="recipe-strip">
      <span class="muted" style="font-weight:800;color:#e5bd6c;">塗油配方（遠距關係・存在範圍+30%，天賦已點勿重複塗！）：</span>
      <span class="recipe-unit"><img src="./icons/emotion_guilt.webp" alt="">稀釋的液態罪惡</span>
      <span class="recipe-op">＋</span>
      <span class="recipe-unit"><img src="./icons/emotion_envy.webp" alt="">液態忌妒</span>
      <span class="recipe-op">＋</span>
      <span class="recipe-unit"><img src="./icons/emotion_paranoia.webp" alt="">液態偏執</span>
      <span class="recipe-op">→</span>
      <span class="recipe-unit hl"><img src="./icons/delirium_decanter.webp" alt="">放入醒酒器塗油</span>
    </div>
    <table style="margin-top:10px;">
      <tr><th>核心天賦（塗油）</th><th>3 顆情緒配方（1.0 實測精確）</th><th>效果與推薦階段</th></tr>
      <tr><td><strong>遠距關係</strong></td><td><code>稀釋的液態罪惡</code> ＋ <code>液態忌妒</code> ＋ <code>液態偏執</code></td><td>+30% 存在範圍（~13 Ex，<strong>僅限天賦樹還沒點時用</strong>）</td></tr>
      <tr><td><strong>重度飲用者</strong></td><td><code>液態忌妒</code> × 3</td><td>血瓶回復 +30%＋護衛（~24 Ex，極便宜保命 CP 值）</td></tr>
      <tr><td><strong>群體癲狂</strong></td><td><code>液態厭惡</code> × 2 ＋ <code>液態忌妒</code> × 1</td><td>+6% 友方與自身攻速（~40 Ex，<strong>中期增傷首選</strong>）</td></tr>
      <tr><td><strong>巨大追隨者</strong></td><td><code>液態忌妒</code> ＋ <code>稀釋的液態罪惡</code> ＋ <code>濃縮液態孤立</code></td><td>+20% 更多召喚物傷害與生命（~229 Ex，<strong>後期畢業解放寶石洞</strong>）</td></tr>
    </table>
    <div class="guide-note">提醒：黑鏡觸發後只要「霧還在（倒數還沒歸零）」內把王打死就算 1 隻；右鍵點情緒是強化珠寶，塗項鍊一定要放醒酒器。</div>
  </div>

  <!-- 2. Mountain Biome & Tablets Official Icons -->
  <div class="card" id="diag-mountain">
    <h2><img class="poe-ic md" src="./icons/biome_mountain.webp" alt="">2. 刷山地＆碑牌塞法（6 大生態官方圖示）</h2>
    <div class="biome-strip">
      <div class="biome-chip hl">
        <div class="poe-slot sm hl"><img src="./icons/biome_mountain.webp" alt="山地"></div>
        <div class="icon-meta"><div class="icon-title" style="color:var(--gold);">★ 山地（前期必刷）</div><div class="icon-desc">第17點 +60% 碑牌</div></div>
      </div>
      <div class="biome-chip">
        <div class="poe-slot sm"><img src="./icons/biome_swamp.webp" alt="沼澤"></div>
        <div class="icon-meta"><div class="icon-title">沼澤</div><div class="icon-desc">崇高 15% 變混沌</div></div>
      </div>
      <div class="biome-chip">
        <div class="poe-slot sm"><img src="./icons/biome_desert.webp" alt="沙漠"></div>
        <div class="icon-meta"><div class="icon-title">沙漠</div><div class="icon-desc">怪物效用 / 2倍稀有</div></div>
      </div>
      <div class="biome-chip">
        <div class="poe-slot sm"><img src="./icons/biome_water.webp" alt="水域"></div>
        <div class="icon-meta"><div class="icon-title">水域</div><div class="icon-desc">+20% 通貨寶箱</div></div>
      </div>
      <div class="biome-chip">
        <div class="poe-slot sm"><img src="./icons/biome_grass.webp" alt="草原"></div>
        <div class="icon-meta"><div class="icon-title">草原</div><div class="icon-desc">+20% 怪物效用</div></div>
      </div>
      <div class="biome-chip">
        <div class="poe-slot sm"><img src="./icons/biome_forest.webp" alt="森林"></div>
        <div class="icon-meta"><div class="icon-title">森林</div><div class="icon-desc">+18% 稀有怪</div></div>
      </div>
    </div>
    <div class="recipe-strip">
      <span class="muted" style="font-weight:800;">地圖裝置塞法：</span>
      <span class="recipe-unit"><img src="./icons/waystone.webp" alt="">6 詞換界石</span>
      <span class="recipe-op">＋</span>
      <span class="recipe-unit"><img src="./icons/tablet_irradiated.webp" alt="">3× 輻照碑牌</span>
      <span class="recipe-op">→</span>
      <span class="recipe-unit hl"><img src="./icons/tablet_abyss.webp" alt="">噴深淵碑牌 (~16C)</span>
      <span class="recipe-op">→</span>
      <span class="recipe-unit hl"><img src="./icons/orb_chaos.webp" alt="">賣混沌石換裝</span>
    </div>
    <ol class="guide-steps">
      <li><strong>怎麼挑圖</strong>：點出輿圖第 5 步（山地 +20% 掉量）與第 17 步（<strong>山地 +60% 碑牌</strong>）後，大地圖專往「高山／雪山／岩壁」地形走。</li>
      <li><strong>怎麼塞滿洞</strong>：白換界石點 <img class="poe-ic" src="./icons/orb_alchemy.webp" alt="">點金（4詞開2洞），再補 2 顆 <img class="poe-ic" src="./icons/orb_exalted.webp" alt="">崇高（6詞開滿3洞），全塞便宜的 <img class="poe-ic" src="./icons/tablet_irradiated.webp" alt="">輻照碑牌強制出機制狂噴碑牌。</li>
      <li><strong>打到先變現</strong>：<img class="poe-ic" src="./icons/tablet_abyss.webp" alt="">深淵（~16C）、<img class="poe-ic" src="./icons/tablet_ritual.webp" alt="">祭祀、<img class="poe-ic" src="./icons/tablet_breach.webp" alt="">裂痕碑牌前期直接賣 C 滾裝備。</li>
    </ol>
  </div>

  <!-- 3. Atlas Map Icons Quick Reference -->
  <div class="card" id="diag-war">
    <h2><img class="poe-ic md" src="./icons/map_war.webp" alt="">3. 異界大地圖常見圖示速查（一秒認出）</h2>
    <div class="icon-grid">
      <div class="icon-item hl">
        <div class="poe-slot hl"><img src="./icons/map_fortress.webp" alt="阿特拉斯要塞"></div>
        <div class="icon-meta"><div class="icon-title">阿特拉斯要塞（西北）</div><div class="icon-desc">拿主輿圖天賦點 0→75 與解鎖三大師，最優先推。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_tower.webp" alt="先行者高塔"></div>
        <div class="icon-meta"><div class="icon-title">先行者高塔</div><div class="icon-desc">打完開一大圈視野，並幫周圍格子上詞綴。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_war.webp" alt="瓦雷克國戰"></div>
        <div class="icon-meta"><div class="icon-title">1.0 瓦雷克國戰</div><div class="icon-desc">不用回章節補小關，直接找異界瓦雷克選陣營（新手推「艾茲麥」）。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_castle.webp" alt="國戰城堡"></div>
        <div class="icon-meta"><div class="icon-title">國戰城堡／核平區</div><div class="icon-desc">可當跳板瞬移、卡 T1 刷「殞落之形」；卡魯核平區等買完受祈聖君、穩刷 T14 再去。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_abyss.webp" alt="深淵"></div>
        <div class="icon-meta"><div class="icon-title">深淵（東）</div><div class="icon-desc">最貴的深淵碑牌（~16C）與古老深淵骨頭產地。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_breach.webp" alt="裂痕"></div>
        <div class="icon-meta"><div class="icon-title">裂痕（南）</div><div class="icon-desc">掉催化劑與裂痕石（~1D），穩定收益。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_ritual.webp" alt="祭祀"></div>
        <div class="icon-meta"><div class="icon-title">祭祀（西）</div><div class="icon-desc">貢品買預兆；祭祀碑牌洗重骰次數可翻倍賣。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_expedition.webp" alt="探險"></div>
        <div class="icon-meta"><div class="icon-title">探險／出海（東南）</div><div class="icon-desc">中後期核平區養遺物、出海刷阿德爾符文。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/map_temple.webp" alt="瓦爾神廟"></div>
        <div class="icon-meta"><div class="icon-title">瓦爾神廟（北）</div><div class="icon-desc">後期拼房間做雙腐化與插槽改造。</div></div>
      </div>
      <div class="icon-item">
        <div class="poe-slot"><img src="./icons/waystone.webp" alt="換界石"></div>
        <div class="icon-meta"><div class="icon-title">不卡門票秘訣</div><div class="icon-desc">快沒換界石就專挑「頭目圖」打必掉票，或同階 3 顆丟重鑄台 3 合 1 升階。</div></div>
      </div>
    </div>
    <div class="guide-note">章節補課進度：你的 24 天賦點與 100 精魂都已拿滿，只差第四章 <code>希內科拉之眼</code>（+5% 最大魔力），抽空 1 分鐘順手補拿即可。</div>
  </div>
</section>

<section class="view" id="view-game-tools">
  <div class="card sky">
    <h2>📦 零課金倉庫自動分類配置（只有通貨頁＋輿圖頁＋一般倉庫頁）</h2>
    <div class="muted" style="margin-bottom:8px;"><strong>核心秘訣：一般倉庫頁「可以同時複選多個自動歸類（親和性 Affinity）」！</strong>對分頁標題按右鍵（手把按分頁設定鍵）勾選親和性後，打完圖無腦快速存入就會自動飛進對應頁。</div>
    <table>
      <tr><th>倉庫分頁</th><th>親和性勾選設定（自動飛進去）</th><th>用途與清理技巧</th></tr>
      <tr><td><strong>一般頁 1（最左邊）</strong></td><td><strong>全部不勾！（留空當快倒桶）</strong></td><td>打完圖整包無腦全按快速存入：材料自動飛走，剩餘裝備／珠寶留這頁，滿了再一起查價清。</td></tr>
      <tr><td><strong>通貨頁</strong></td><td><code>通貨</code></td><td>專屬頁自動收所有通貨。</td></tr>
      <tr><td><strong>輿圖／換界石頁</strong></td><td><code>換界石（地圖）</code></td><td>專屬頁自動收所有換界石。</td></tr>
      <tr><td><strong>一般頁 2（賽季材料頁）</strong></td><td><strong>複選</strong>：<code>譫妄</code> ＋ <code>裂痕</code> ＋ <code>祭祀</code> ＋ <code>深淵</code> ＋ <code>探險</code> ＋ <code>精髓</code></td><td>全是 1×1 可堆疊小格，一頁塞全季綽綽有餘；定期去藏身處<strong>艾瓦通貨交易所</strong>把碎片／催化劑／情緒全換成 C 放通貨頁，永不爆倉！</td></tr>
      <tr><td><strong>一般頁 3（碑牌＆符文頁）</strong></td><td><strong>複選</strong>：<code>鑲嵌物（符文／魔偶）</code> ＋ <code>碑牌／碎片</code></td><td>碑牌集中在這頁，直接從本手冊<strong>一鍵複製正則</strong>貼進搜尋欄，3 秒篩出高價深淵／祭祀碑牌賣錢！</td></tr>
      <tr><td><strong>一般頁 4（寶石藥劑傳奇）</strong></td><td><strong>複選</strong>：<code>寶石</code> ＋ <code>藥劑／護符</code> ＋ <code>傳奇</code></td><td>低等未切割寶石與無價傳奇定期清掉即可。</td></tr>
    </table>
    <div class="muted" style="margin-top:8px;">💡 <strong>進階小技巧</strong>：① <code>Ctrl + Shift + 左鍵</code> 可暫時無視自動歸類，強塞在當前頁；② 同一個類別只能勾在「一頁」上（重複勾會跳去最後設的那頁）；③ 善用倉庫上方免費<strong>資料夾（Folder）</strong>把 2–4 頁收成一組不佔版面。</div>
  </div>

  <div class="card sky">
    <h2>🧰 本機 PoE2 輔助工具＆熱鍵速查（跨賽季通用）</h2>
    <table>
      <tr><th>工具</th><th>操作與核心用途</th></tr>
      <tr><td><strong>ExileAppraiser（自訂強化版）</strong></td><td>Xbox 手把 <span class="kbd">LB + RS</span> 鎖定查價、<span class="kbd">LB + Back</span> 選單；鍵盤 <span class="kbd">Ctrl+D</span> 查價、<span class="kbd">F5</span> 回藏身處。支援繁中通貨、白裝免篩直查底材價、高價金邊特效。</td></tr>
      <tr><td><strong>PoE Market Zh（市集書籤）</strong></td><td>桌面匯入 <code>PoE2_惡魔貓侍從_Lv68到中配升級_PoeMarketZh書籤.json</code>（11 筆全設為 <code>available</code> 含即刻買＋在線面交，可開 <strong>Live Search</strong> 蹲便宜貨）。</td></tr>
      <tr><td><strong>遊戲內天賦規劃器</strong></td><td>天賦介面左上角套用 <code>惡魔貓_蛇咬拳大師侍從</code>（含 55–97 繁中分段指引）。</td></tr>
      <tr><td><strong>物品過濾器</strong></td><td>官方訂閱 <code>A2Oe47SM</code>（NeverSink <code>5-UberStrict</code>，每 4 小時隨市場自動變色標亮高價物）。</td></tr>
      <tr><td><strong>PoE2 交易站鐵律</strong></td><td>查裝備一律用 <code>線上／即刻直購（available）</code>，不要只鎖即刻買以免漏掉便宜貨；買技能裝必先鎖技能等級上限。</td></tr>
    </table>
  </div>
</section>

<section class="view" id="view-game-regex">
  <div class="card gold">
    <h2>🎯 平常刷圖帶哪 3 顆碑牌？＋ 洗碑牌黃金順序（點出「卓越之境」後必看）</h2>
    <ul class="clean">
      <li><strong>高價／自用先分倉最省事</strong>：高價深淵／裂痕／探險／祭祀另放一頁；平常趕路推圖只需搜 <code>輻照|總督</code> 直接抓 <strong>2× 輻照 ＋ 1× 總督</strong>（沒頭目就 <strong>3× 輻照</strong>），進<strong>核平區／淨化區／強王肥圖</strong>再改搜效用數量詞挑最強自用！</li>
      <li><strong>洗碑牌黃金步驟（惡魔貓 12/30 口訣）</strong>：先 <strong>蛻變 → 增幅</strong>，貼下方正則看有沒有亮 → <strong>沒亮直接用點金石洗</strong>（吃滿卓越之境稀有＋1詞）；<strong>有亮高價詞再上富豪、崇高</strong>拚滿詞賣大錢！</li>
      <li><strong>沒掉輻照／總督碑牌？</strong>先確認輿圖樹下半部已點出：左下 <code>億萬年的汙染</code>（掉輻照碑牌）、右下 <code>億萬年的宰制</code>（強王必掉總督碑牌）。</li>
    </ul>
    <div id="regexDailySelf" style="margin-top:10px;"></div>
  </div>
  <div class="card sky">
    <h2>📋 1.0 倉庫搜尋正則（點一下自動複製，進遊戲倉庫右下搜尋框 <span class="kbd">Ctrl+V</span>）</h2>
    <div class="muted">同步整理自惡魔貓《流亡者典籍》1.0 正則庫（2026-12-30 最新版）：亮起來的就是高價／高詞綴碑牌與肥圖！</div>
  </div>
  <div class="grid-2">
    <div>
      <h3 style="color:var(--gold);margin:4px 0 10px;">🪨 八大碑牌高價詞綴正則</h3>
      <div id="regexTablets"></div>
    </div>
    <div>
      <h3 style="color:var(--emerald);margin:4px 0 10px;">🗺️ 換界石（地圖）通用篩選正則</h3>
      <div id="regexMaps"></div>
    </div>
  </div>
</section>

<!-- ========================================================= -->
<!-- SCOPE 2: 🗓️ 賽季（1.0.1 瓦爾克拉斯征服者：輿圖/刷錢/八方位） -->
<!-- ========================================================= -->

<section class="view active" id="view-season-atlas">
  <div class="card gold">
    <h2>🗺️ 1.0 異界主輿圖天賦 0 → 75 點（按 <span class="kbd">Ctrl+U</span> 開啟）</h2>
    <ul class="clean">
      <li><strong>不怕點錯</strong>：1.0 主輿圖天賦僅 <strong>75 點</strong>，後期幾乎會全部點滿；前期照順序點決定「最快爽到門票＋碑牌＋混沌石」。</li>
      <li><strong>方框節點直接顯示 <code>選1 / 選2 / 選3</code></strong>：對應遊戲內選項順序且<strong>隨時免費切換</strong>，免洗點費！點下方「🔢 只看多選 1/2/3」可一次掃完全部 30 顆。</li>
      <li><strong>🔥 上半部解鎖條件（燃燒豐碑）</strong>：點不到 <code>療癒大地</code>／<code>卓越之境</code> 等上半部節點時，需先推進西北方「阿特拉斯要塞」主線 → 通關<strong>西側／東側謎團密室</strong>拿任務碎片 → 擊敗任務版<strong>灰燼仲裁者（Lv 74）</strong>解鎖（首次任務不可用市集碎片硬塞）。</li>
    </ul>
    <div class="pill-row">
      <span class="tag p1">● 階段 1（1–10點）：神殿練等＋保門票＋輻照碑牌</span>
      <span class="tag p2">● 階段 2（11–22點）：山地 +60% 碑牌＋點金碑牌＋沼澤轉混沌</span>
      <span class="tag p3">● 階段 3（23–39點）：頂部三神力＋城塞王危機碎片</span>
      <span class="tag p4">● 階段 4（40–75點）：補齊下路法陣／複製金怪／流亡者</span>
    </div>
  </div>

  <div class="prog-wrap">
    <div><strong>本季天賦進度：</strong><span id="atlasCount" class="price">0</span> / 75 點</div>
    <div class="prog-bar-bg"><div class="prog-bar-fill" id="atlasBar"></div></div>
    <button class="btn-sm" onclick="markPhase(1)">勾完階段1 (10點)</button>
    <button class="btn-sm" onclick="markPhase(2)">勾完階段2 (22點)</button>
    <button class="btn-sm" onclick="markPhase(3)">勾完階段3 (39點)</button>
    <button class="btn-sm" onclick="resetAtlas()">重置</button>
  </div>

  <div class="atlas-layout">
    <div class="svg-box">
      <div class="svg-toolbar">
        <span class="muted">👆 左右滑動看中文天賦名，點節點看詳情（起點在最下方）</span>
        <button class="btn-sm active" id="zoomBtn" onclick="toggleSvgZoom()">🔍 大字檢視：開（點此切全景）</button>
      </div>
      <div class="svg-scroll" id="svgScroll">
        <svg id="atlasSvg" viewBox="{bounds['minX']} {bounds['minY']} {bounds['maxX']-bounds['minX']} {bounds['maxY']-bounds['minY']}"></svg>
      </div>
    </div>

    <div class="drawer-backdrop" id="atlasBackdrop" onclick="closeMobileDrawer()"></div>
    <aside class="atlas-detail" id="atlasDetail">
      <div class="muted">點擊左側輿圖節點或下方清單查看詳細說明</div>
    </aside>
  </div>

  <div class="card" style="margin-top:14px;">
    <h2>✅ 1 → 75 點手把手照點清單（100% 遊戲官方繁中名稱）</h2>
    <div class="step-controls">
      <input class="search-input" id="atlasSearch" placeholder="搜尋天賦名稱或關鍵字（如：山地、破裂石、混沌石、碑牌）...">
      <button class="btn-sm active" data-pf="all" onclick="setPhaseFilter('all', this)">全部 (75)</button>
      <button class="btn-sm" data-pf="multi" onclick="setPhaseFilter('multi', this)" style="border-color:rgba(16,185,129,0.55);color:#6ee7b7;">🔢 只看多選 1/2/3 (30)</button>
      <button class="btn-sm" data-pf="1" onclick="setPhaseFilter('1', this)">階段1</button>
      <button class="btn-sm" data-pf="2" onclick="setPhaseFilter('2', this)">階段2</button>
      <button class="btn-sm" data-pf="3" onclick="setPhaseFilter('3', this)">階段3</button>
      <button class="btn-sm" data-pf="4" onclick="setPhaseFilter('4', this)">階段4</button>
    </div>
    <div id="atlasChecklist"></div>
  </div>
</section>

<section class="view" id="view-season-farm">
  <div class="card gold">
    <h2><img class="poe-ic md" src="./icons/biome_mountain.webp" alt="">1.0.1 剛進異界：0 門檻「山地產碑牌」最快脫貧 4 步驟</h2>
    <div class="muted" style="margin-bottom:8px;">剛進異界小怪本來就難直接掉 <img class="poe-ic" src="./icons/orb_divine.webp" alt="">神聖石，前期最穩的是「農高價白板碑牌賣給大佬換 <img class="poe-ic" src="./icons/orb_chaos.webp" alt="">混沌石」！</div>
    <ol class="clean">
      <li><strong><img class="poe-ic" src="./icons/waystone.webp" alt="">門票點金 GO（＆ T16 來源）</strong>：白換界石點 <img class="poe-ic" src="./icons/orb_alchemy.webp" alt="">點金變 4 詞（2 洞碑牌），打得順補 2 <img class="poe-ic" src="./icons/orb_exalted.webp" alt="">崇高到 6 詞（插滿 3 洞）；⚠️ <strong>自然掉落最高只到 T15（Lv 79）</strong>，想要 <strong>T16</strong> 必拿 6 詞稀有 T15 用瓦爾寶珠腐化升階！</li>
      <li><strong>塞滿 2～3 顆 <img class="poe-ic" src="./icons/tablet_irradiated.webp" alt="">「輻照」＋<img class="poe-ic" src="./icons/tablet_boss.webp" alt="">「總督」碑牌</strong>：輻照會強制塞 <strong>2～3 個額外機制</strong>噴高價碑牌，總督強化強王掉換界石與數量（需先點輿圖左下 <code>億萬年的汙染</code> 與右下 <code>億萬年的宰制</code> 才會穩掉）。</li>
      <li><strong>專往大地圖 <img class="poe-ic" src="./icons/biome_mountain.webp" alt="">「高山／山地」走</strong>：點出輿圖第 17 點 <code>山地精通 → +60% 碑牌數量</code> 後一路踩山地，同時順便解完 5 隻 <img class="poe-ic" src="./icons/delirium_mirror.webp" alt="">迷霧王塗油任務。</li>
      <li><strong>打到的高價碑牌先賣 C 換裝</strong>：
        <ul class="clean" style="margin-top:4px;">
          <li><strong><img class="poe-ic" src="./icons/tablet_abyss.webp" alt="">深淵碑牌</strong>：白板 ~<span class="price">15–16C</span>（噴 1 顆就買得起 <img class="poe-ic" src="./icons/gear_monarch.webp" alt=""><code>受祈聖君</code>！）</li>
          <li><strong><img class="poe-ic" src="./icons/tablet_ritual.webp" alt="">祭祀／<img class="poe-ic" src="./icons/tablet_expedition.webp" alt="">探險／<img class="poe-ic" src="./icons/tablet_breach.webp" alt="">裂痕碑牌</strong>：白板都有幾 C；好詞綴可賣十幾 D</li>
          <li><strong>高價掉落物</strong>：<img class="poe-ic" src="./icons/orb_fracture.webp" alt="">破裂石 <span class="price">~4.3D</span>｜裂痕石 <span class="price">~1D</span>｜危機碎片 <span class="price">~2–3D</span>｜古老深淵骨頭 <span class="price">~1.8–7D</span></li>
        </ul>
      </li>
    </ol>
  </div>

  <div class="grid-2">
    <div class="card">
      <h2><img class="poe-ic md" src="./icons/map_castle.webp" alt="">中期進階：T1 國戰壓戰力卡城堡（69 等圖即可）</h2>
      <ul class="clean">
        <li><strong>主動降戰力</strong>：進場只要達「最低戰力需求」即可（全派<strong>坦克兵</strong>），用比敵人低的戰力打贏 → 下一場敵軍戰力門檻就會一路降（可從 1.7 萬壓到 5,000）。</li>
        <li><strong>卡「拉斯米爾城堡」專刷 <img class="poe-ic" src="./icons/gear_fallen_formation.webp" alt=""><code>殞落之形（~10D）</code></strong>：故意留旁邊 2 隻軍閥不打，觸發「呼喚軍閥」就會固定開出拉斯米爾城堡！</li>
        <li><strong>⚠️ 招募前哨鐵律</strong>：遇到招募前哨絕不要隨便拿低詞圖打！必放<strong>換界石掉落 ≥130% ＋ 放滿 3 碑牌</strong>才能招滿 1,000 兵。</li>
      </ul>
    </div>

    <div class="card">
      <h2><img class="poe-ic md" src="./icons/map_attack.webp" alt="">後期進階：核平區 4 大招（T15–16 成形再用）</h2>
      <ul class="clean">
        <li><strong>核平區是什麼？</strong>卡魯陣營丟核彈炸毀城堡留下的 <strong>200+ 張紅色區域</strong>，免費自帶 <strong>+100% 更多怪物效用</strong>（開陣營「戰力影響」找最近路線走進去）。</li>
        <li><strong>不必硬塞 200% 譫妄</strong>：直接插滿碑牌逛就夠肥。</li>
        <li><strong>打大紅點變淨化區</strong>：保留 +100% 效用再送高稀有度，淨化金怪掉 <img class="poe-ic" src="./icons/orb_fracture.webp" alt=""><strong>破裂石（~4.3D）</strong>。</li>
        <li><strong>頂配／逆向套利</strong>：最強是 <img class="poe-ic" src="./icons/map_expedition.webp" alt=""><strong>探險養維里西姆遺物</strong>（頂碑牌 60D+）；也可逆向去<strong>右下角出海</strong>（阿德爾符文暴漲到 ~220D，出海材料大跌）。</li>
        <li><strong>存到 50C+ 進階洗碑牌</strong>：用便宜 C 搭正則頁把祭祀／深淵碑牌洗出重骰次數／無盡深淵翻倍賣。</li>
      </ul>
    </div>
  </div>

  <div class="card danger">
    <h2>🚫 1.0.1 異界小白 4 大避雷紅線</h2>
    <ul class="clean">
      <li><strong>別在 Lv 68 硬擠核平區或 200% 譫妄</strong>：進去只會掉經驗，先靠山地賣碑牌湊齊啟動裝。</li>
      <li><strong>別碰「腰帶血瓶賭博」</strong>：惡魔貓實測點 56 條全槓龜，純大後期玩法。</li>
      <li><strong>別把高價深淵／祭祀碑牌亂塞白圖</strong>：前期塞便宜輻照碑牌刷圖，高價碑牌直接賣 C 滾裝備。</li>
      <li><strong>1.0.1 國戰別亂花兵打低階小戰役</strong>：1.0.1 下修小戰役獎勵、大修高階大戰役（2–4 萬兵一場噴 3D＋鐵砧）。</li>
    </ul>
  </div>
</section>

<section class="view" id="view-season-regions">
  <div class="card gold">
    <h2>🧭 1.0 輿圖八方位機制速查</h2>
    <table>
      <tr><th>方位</th><th>機制</th><th>主要用途與產出</th><th>新手優先</th></tr>
      <tr><td><strong>西北</strong></td><td><img class="poe-ic" src="./icons/map_fortress.webp" alt="">阿特拉斯要塞</td><td>拿<strong>主輿圖天賦點</strong>、解鎖<strong>三大師</strong>、推異界主線</td><td><span class="tag hot">⭐⭐⭐⭐⭐ 最優先</span></td></tr>
      <tr><td><strong>西南</strong></td><td><img class="poe-ic" src="./icons/map_delirium.webp" alt="">譫妄（Delirium）</td><td>解鎖 <img class="poe-ic" src="./icons/delirium_decanter.webp" alt=""><code>凋萎敗柳</code> <strong>項鍊塗油</strong>、珠寶情緒通貨</td><td><span class="tag p1">⭐⭐⭐⭐ 必解塗油</span></td></tr>
      <tr><td><strong>東</strong></td><td><img class="poe-ic" src="./icons/map_abyss.webp" alt="">深淵（Abyss）</td><td>選擇式做裝、<strong>無盡深淵</strong>、<img class="poe-ic" src="./icons/tablet_abyss.webp" alt="">深淵碑牌（~16C）與古老骨頭</td><td><span class="tag p2">⭐⭐⭐⭐ 中期暴利</span></td></tr>
      <tr><td><strong>南</strong></td><td><img class="poe-ic" src="./icons/map_breach.webp" alt="">裂痕（Breach）</td><td>起源之樹做裝、催化劑、裂痕石（~1D）與雙王囊腫（~5–6D）</td><td><span class="tag p2">⭐⭐⭐⭐ 穩定收益</span></td></tr>
      <tr><td><strong>西</strong></td><td><img class="poe-ic" src="./icons/map_ritual.webp" alt="">祭祀（Ritual）</td><td>貢品商店買傳奇／天價預兆（Omen），<img class="poe-ic" src="./icons/tablet_ritual.webp" alt="">祭祀碑牌洗重骰超賺</td><td><span class="tag p3">⭐⭐⭐ 中後期</span></td></tr>
      <tr><td><strong>東南</strong></td><td><img class="poe-ic" src="./icons/map_expedition.webp" alt="">探險／卡爾葛出海</td><td>炸遺物、符文鍛造、<strong>阿德爾符文（~220D）</strong>，核平期逆向套利</td><td><span class="tag p3">⭐⭐⭐ 中後期</span></td></tr>
      <tr><td><strong>北</strong></td><td><img class="poe-ic" src="./icons/map_temple.webp" alt="">瓦爾神廟</td><td>拼房間蓋神廟、瓦爾雙腐化與插槽改造</td><td><span class="tag p4">⭐⭐ 後期進階</span></td></tr>
    </table>
  </div>

  <div class="card">
    <h2>🧙 1.0 三大輿圖大師點數解鎖＆4 層推薦點法（皆可蹭圖・同排不限點 1 個・隨時免費切換）</h2>
    <table>
      <tr><th>大師＆適用時機</th><th>4 點天賦解鎖方式</th><th>推薦點法（按 1～4 層）</th></tr>
      <tr>
        <td><strong>多里亞尼</strong><br><span class="muted">平常刷圖首選</span></td>
        <td>打猩紅 <strong><code>腐化聖域</code></strong>（需 ≥4 詞換界石）拿前 3 點 → 第 4 點擊敗 <strong><code>禁錮之怒</code></strong>（可蹭圖）。</td>
        <td>
          <strong>1 層</strong>：每條詞 +2% 怪物效用／稀有怪詞／稀有度（怕死可切額外復活）。<br>
          <strong>2 層</strong>：首推<strong>「地圖區域被照耀（即輻照 +1 怪等）」</strong>省 1 格輻照碑牌；拿到 3～4 點後同排可再加點<strong>「換界石前／後綴效用 +25%」</strong>（兩顆同時吃）。<br>
          <strong>3 層</strong>：15% 區域淨化或腐化（趕路可換 10% 開鄰近圖）。<br>
          <strong>4 層</strong>：強大頭目 5% 顯露城塞＋巔峰王 25% 多掉傳奇（或 20% 守衛地貌轉換器）。
        </td>
      </tr>
      <tr>
        <td><strong>賈多</strong><br><span class="muted">刷碑牌效用／奇點／血裔輔助／卓越裝</span></td>
        <td>4 張奇點圖各通關 1 次（各 +1 點，可蹭圖）：<strong><code>封印的寶庫</code></strong>、<strong><code>翠玉群島</code></strong>（漩渦）、<strong><code>神聖水源地</code></strong>（沙塵暴）、<strong><code>廢棄宅邸</code></strong>（蝙蝠）。</td>
        <td>
          <strong>1 層</strong>：稀有箱／傳奇保險箱 +100%（或強大頭目多掉 1 傳奇）。<br>
          <strong>2 層</strong>：完成圖 5% 顯露鄰近奇點圖（找奇點必點）或保險箱／傳奇怪掉神祕鑰匙。<br>
          <strong>3 層</strong>：<strong>隨機 +0%–40% 碑牌詞綴效用</strong>（極致碑牌必點）或額外內容 +20%。<br>
          <strong>4 層</strong>：<strong>+50% 卓越裝備掉落</strong> 或 <strong>+35% 血裔輔助掉落</strong>（打巔峰王慎點，王減傷 35%）。
        </td>
      </tr>
      <tr>
        <td><strong>希爾妲</strong><br><span class="muted">後期 Juicy 肥圖／堆稀有怪與刷王／多碑牌</span></td>
        <td>於起點西南營地解鎖後，刷地圖標記的「<strong>大野獸</strong>」狩獵圖（隨換界石階級解 1～4 點）。</td>
        <td>
          <strong>1 層</strong>：<strong>+15% 稀有怪＋25% 額外怪詞</strong>（缺高階票改點 25% 升格強大頭目；炸探險可點符文怪）。<br>
          <strong>2 層</strong>：每殺 100 強度怪，頭目效用 +2%。<br>
          <strong>3 層</strong>：<strong>每種不同碑牌類型 +8% 碑牌效用</strong>（3 種碑牌直接 +24%！）或帶詞傳奇怪效用 +40%。<br>
          <strong>4 層</strong>：<strong>25% 把 1 隻稀有怪換成隨機地圖王（5% 換 3 隻）</strong>（或 45% 讓總督影響力雙倍）。
        </td>
      </tr>
    </table>
    <div class="muted" style="margin-top:8px;">💡 <strong>實戰混搭小訣竅</strong>：同排不限點 1 個！例如多里亞尼拿到 4 點後，平常刷圖可「<strong>1 層效用 ＋ 2 層被照耀（+1 怪等） ＋ 2 層換界石前／後綴 +25% ＋ 3 層淨化／腐化</strong>」，效益比硬點 4 層還穩。</div>
  </div>

  <div class="card purple">
    <h2>🏰 1.0 征服者陣營選擇＆最後堡壘速查（核平區跳板）</h2>
    <ul class="clean">
      <li><strong>解鎖順序</strong>：往大地圖發光的 <strong><code>最後堡壘</code></strong>（任務「受困村莊」）推圖 → 依序攻下 3 座軍閥城堡（<code>拉斯米爾</code>／<code>拉札林</code>／<code>莫魯科亞</code>）拿 3 枚印記 → 找 <strong><code>希維拉</code></strong> 選陣營並開啟堡壘建設。</li>
      <li><strong>三大陣營取捨</strong>：
        <br>• <strong>卡魯（核平區跳板首選）</strong>：城堡最貼近核平區，開「戰力影響」找最近路線直接跳！建設順序：<strong><code>翠玉採石場</code> → <code>翠玉雕刻坊</code> → <code>漁村</code> → <code>先祖神殿</code></strong>。
        <br>• <strong>艾茲麥</strong>：玩家最多、城堡覆蓋廣、稀有度加成最穩。
        <br>• <strong>馬拉克斯</strong>：產兵速度最快，適合衝高階大戰役。
      </li>
      <li><strong>⚠️ 換邊代價</strong>：雖可用 <code>背叛陣營</code> 切換，但會<strong>重置已蓋好的堡壘建築並進入冷卻</strong>，選陣營前先想好要跳核平還是農大戰役。</li>
    </ul>
  </div>
</section>

<!-- ========================================================= -->
<!-- SCOPE 3: ⚔️ 流派（斷罪驍騎・15倍擊中粉碎掌・囚神杵侍從）     -->
<!-- ========================================================= -->

<section class="view" id="view-build-gear">
  <div class="daily-card" id="dailyReportBox">
    <h2>🩺 最新機體健檢與建議 <span class="tag p2" id="dailyDateTag">載入中</span></h2>
    <div id="dailyReportBody" class="muted">載入最新機體分析中…</div>
  </div>

  <div class="card purple">
    <h2>⚔️ 斷罪驍騎侍從｜Lv 90 關鍵體質基準與實戰切換提醒</h2>
    <div class="stat-bar">
      <div class="stat-cell"><div class="stat-k">等級 / 昇華</div><div class="stat-v">Lv 90 斷罪驍騎（8 昇華）</div></div>
      <div class="stat-cell"><div class="stat-k">生命 / 護盾</div><div class="stat-v">3,110 / 317</div></div>
      <div class="stat-cell"><div class="stat-k">護甲 / 未插旗 EHP</div><div class="stat-v">6,545 / 10,452</div></div>
      <div class="stat-cell"><div class="stat-k">真實火/冰/電/混抗</div><div class="stat-v" style="color:var(--emerald);">75/75/75/<span style="color:#fbbf24;">60%</span></div></div>
      <div class="stat-cell"><div class="stat-k">未插旗溢抗（火/冰/電）</div><div class="stat-v" style="color:#fbbf24;">+5 / +3 / +15%</div></div>
    </div>
    <div class="reminder-box">
      <strong>📌 Lv 90 四昇華＋雙 6 連後核心推進清單：</strong>① <strong>確認武器組 I 精魂不超支</strong>（紅線雙綠獠牙只勾 <code>無畏突刺</code>，關閉光環並把 <code>鋼鐵暴雨</code> 限綁武器組 II）；② <strong>第 3＋4 昇華直點 <code>榮譽附體 → 宣誓者</code></strong>，後續天賦補 <code>水晶化免疫 → 心心向榮 → 寶石愛好者</code>（2 珠寶洞已對標惡魔貓 Lv 97，不必花 5+ 點硬開第 3 洞）；③ <strong>裝備優先換高血＋混抗＋冰抗右戒</strong>把混抗拉滿 75%，補齊 <code>鋼鐵暴雨</code> 20%Q＋<code>延長持續時間 II</code> 與護符 20%Q；遠程大目標直存 <code>殞落之形</code> 與 <code>均衡之符</code>！
    </div>
  </div>

  <div class="card gold">
    <h2>🛒 推薦升級裝備・一鍵直達拍賣（1.0 最新詞綴＋挑高優先指標）</h2>
    <div class="muted" style="margin-bottom:10px;">全部連結皆為 <strong>含即刻買＋線上交易（Available）</strong>，帝國之劍鎖攻速 ≤1.55 防灌水、防具依滿三抗情境精準設好詞綴；點開直接照綠框「哪條越高越好」挑貨！</div>
    <div class="step-controls">
      <button class="btn-sm active" data-gf="all" onclick="setGearFilter('all', this)">全部（13件）</button>
      <button class="btn-sm" data-gf="p0" onclick="setGearFilter('p0', this)">🔥 中期核心（6件）</button>
      <button class="btn-sm" data-gf="p1" onclick="setGearFilter('p1', this)">⚔️ 補強＆輔助（3件）</button>
      <button class="btn-sm" data-gf="p2" onclick="setGearFilter('p2', this)">👑 畢業大件（4件）</button>
    </div>
    <div class="gear-grid" id="gearGrid"></div>
  </div>

  <div class="card purple">
    <h2><img class="poe-ic md" src="./icons/rune_robust.webp" alt="">全部位符文／魔偶／靈魂核心怎麼挑？（直接找艾瓦通貨交易所買最快！）</h2>
    <div class="muted" style="margin-bottom:8px;"><strong>3 秒挑選口訣：</strong>① 三抗未滿 75% → 防具洞先補抗；② 三抗滿了（力量 &lt; 800）→ 玩家＋侍從防具全灌 <img class="poe-ic" src="./icons/rune_robust.webp" alt=""><code>高階堅實符文</code>（+12力）；③ 集結劍只看單下傷，<strong>嚴禁插攻速符文</strong>！</div>
    <table>
      <tr><th>部位</th><th>🔥 現在低中配必插（高 CP）</th><th>👑 中後期畢業升級</th></tr>
      <tr>
        <td><img class="poe-ic" src="./icons/gear_pillar.webp" alt=""><strong>侍從武器</strong><br><span class="muted">囚神杵（2洞）</span></td>
        <td><strong>1× <code>奉承魔偶</code></strong>（<span class="price">~1.7C</span>，+20% 額外隨機元素傷，負抗靠天賦抵銷）＋ <strong>1× <img class="poe-ic" src="./icons/rune_storm.webp" alt=""><code>高階暴風符文</code></strong>（<span class="price">~0.06C</span>，高段電點傷）</td>
        <td><code>奉承魔偶</code> ＋ <code>卡迪根的頓悟</code>（~0.9D）或 <code>克特帕托靈魂核心</code>（~6.7C 攻速）／<code>完美暴風符文</code>（~1.8D）</td>
      </tr>
      <tr>
        <td><img class="poe-ic" src="./icons/gear_bristleboar.webp" alt=""><strong>侍從防具</strong><br><span class="muted">鐵握／邪眼／覆滅／鬃豬／深淵</span></td>
        <td>全部空洞一律插 <strong><img class="poe-ic" src="./icons/rune_robust.webp" alt=""><code>高階堅實符文</code></strong>（+12力，<span class="price">~0.26C</span>；可隨時直接覆蓋舊的低階符文！）</td>
        <td>預算寬裕再升 <code>完美堅實符文</code>（~1.8D）</td>
      </tr>
      <tr>
        <td><img class="poe-ic" src="./icons/gear_commander_sword.webp" alt=""><strong>玩家主手劍</strong><br><span class="muted">指揮官劍／帝國之劍</span></td>
        <td>物理高傷劍插 <strong><img class="poe-ic" src="./icons/rune_iron.webp" alt=""><code>高階鍛鐵符文</code></strong>（<span class="price">~0.16C</span>）；純三元素點傷劍插 <img class="poe-ic" src="./icons/rune_storm.webp" alt=""><img class="poe-ic" src="./icons/rune_glacial.webp" alt=""><img class="poe-ic" src="./icons/rune_desert.webp" alt=""><strong><code>高階暴風／冰川／沙漠符文</code></strong> 撐單下點傷（⚠️ 勿插攻速！）</td>
        <td>物理劍換 <code>完美鍛鐵符文</code>（~1.8D）；元素劍換對應完美元素符文</td>
      </tr>
      <tr>
        <td><img class="poe-ic" src="./icons/gear_chronal_sceptre.webp" alt=""><strong>玩家副手權杖</strong><br><span class="muted">時序權杖（多孔）</span></td>
        <td>插能強化盟友的魔偶：<strong><code>奉承魔偶</code></strong>（~1.7C，友方額外元素傷）、<strong><code>翔鷹魔偶</code></strong>（~0.8C）或 <strong><code>蝮蛇魔偶</code></strong>（~0.2C）</td>
        <td>多孔滿插 <code>奉承魔偶</code>／盟友攻速魔偶</td>
      </tr>
      <tr>
        <td><img class="poe-ic" src="./icons/gear_reverie.webp" alt=""><strong>玩家防具</strong><br><span class="muted">頭／胸／手／鞋</span></td>
        <td>• 缺抗：<img class="poe-ic" src="./icons/rune_desert.webp" alt=""><code>高階沙漠</code>（火）／<img class="poe-ic" src="./icons/rune_glacial.webp" alt=""><code>冰川</code>（冰）／<img class="poe-ic" src="./icons/rune_storm.webp" alt=""><code>暴風</code>（電，皆 <span class="price">~0.05C</span>）<br>• 三抗滿 75%：全插 <img class="poe-ic" src="./icons/rune_robust.webp" alt=""><strong><code>高階堅實符文</code></strong>（+12力，灌給侍從）<br>• 戴受祈聖君想撐血轉火：胸甲可插 <img class="poe-ic" src="./icons/rune_body.webp" alt=""><strong><code>高階肉體符文</code></strong>（~0.17C，最大生命）</td>
        <td>• <strong>鞋子</strong>：換 <code>費爾羅的追擊符文</code>（~4C，加跑速！）<br>• <strong>胸甲</strong>：<img class="poe-ic" src="./icons/soulcore_jiquani.webp" alt=""><code>吉卡尼靈魂核心</code>（~1D，最大生命%）<br>• <strong>補混抗</strong>：<code>特卡蒂靈魂核心</code>（~6.5C）<br>• <strong>打寶</strong>：<code>艾斯卡巴靈魂核心</code>（~1.8D，稀有度）</td>
      </tr>
      <tr>
        <td><strong>武器組 I 雙綠獠牙</strong></td>
        <td colspan="2">打王只切過來戳一下 <code>無畏突刺</code> 掛招架易傷，<strong>不用花錢插貴符文</strong>（留空即可）。</td>
      </tr>
    </table>
  </div>
</section>

<section class="view" id="view-build-play">
  <div class="grid-2">
    <div class="card purple">
      <h2><img class="poe-ic md" src="./icons/skill_shattering_palm.webp" alt="">15 倍擊中粉碎掌・實戰連招</h2>
      <ul class="clean">
        <li><strong>平常刷圖（0 鍵走街）</strong>：停在<strong>武器組 II（集結劍＋權杖）</strong>，開好 <img class="poe-ic" src="./icons/skill_blasphemy.webp" alt=""><code>瀆神＋元素要害</code> 與 <img class="poe-ic" src="./icons/skill_holyflame.webp" alt=""><code>連結：聖焰</code>，走路讓 <img class="poe-ic" src="./icons/skill_summon_squire.webp" alt="">侍從自動瞬移清怪；侍從飛太遠按 <span class="kbd">~</span> 召回護駕。</li>
        <li><strong>單體秒王 4 步驟（對標惡魔貓 Lv 97 實戰）</strong>：
          <ol class="clean" style="margin-top:4px;">
            <li>先丟 <strong><code>寒霜爆</code>（串 <code>強力曝曬</code>）</strong> 掛獨立冰冷曝曬降抗。</li>
            <li>用 <strong><code>裂地斬</code>（必串 <code>地層動盪</code> +2 條 或 <code>岡姆的癲狂</code> +3 條！）</strong> 或 <strong><code>鋼鐵暴雨</code>（Q20＋<code>集中範圍</code>）</strong> 在王腳下瞬間鋪滿 15 根 <code>埋藏之刃</code>，再補 <img class="poe-ic" src="./icons/skill_frostwall.webp" alt=""><strong><code>冰牆</code>（<code>堡壘 II</code> 變圓環＋<code>秘能爆發</code>）</strong> 多 ~10 個碎冰點。</li>
            <li>按 <strong><code>無畏突刺</code>（串 <code>先祖怒嚎 II</code>）</strong> 自動切武器組 I（雙 <code>綠獠牙</code>）戳王掛 10+ 秒 <strong>+113% 承受攻擊傷</strong> → 立刻切回武器組 II。</li>
            <li>站近把王與侍從框進<strong>存在範圍</strong>（<code>Alt</code> 懸停可看圈），侍從 2 掌 <img class="poe-ic" src="./icons/skill_shattering_palm.webp" alt="">15 倍重疊冰爆秒王！</li>
          </ol>
        </li>
      </ul>
    </div>

    <div class="card">
      <h2><img class="poe-ic md" src="./icons/skill_summon_squire.webp" alt="">惡魔貓對標・全技能串法與天賦重點</h2>
      <ul class="clean">
        <li><strong>武器組 I（紅線雙 <code>綠獠牙</code>）</strong>：<strong>只勾 <code>無畏突刺</code></strong>（<code>疾速攻擊 II＋先祖怒嚎 II＋增幅光環 II</code>）。</li>
        <li><strong>武器組 II 核心鋪地＆降抗（全 0 精魂）</strong>：
          <br>• <code>裂地斬</code>：<strong><code>地層動盪</code>（或 <code>岡姆的癲狂</code>）</strong>＋<code>雷導利刃 II</code>＋<code>疾速攻擊 II</code>＋<code>活栓</code>＋<code>機動性</code>
          <br>• <code>鋼鐵暴雨</code>（<strong>敲 20% 品質＝每 5% Q +1 投射物</strong>）：<strong><code>集中範圍</code></strong>＋<code>雷導利刃 II</code>＋<code>疾速攻擊 II</code>＋<code>延長持續時間 II</code>
          <br>• <img class="poe-ic" src="./icons/skill_frostwall.webp" alt=""><code>冰牆</code>：<code>堡壘 II</code>＋<code>秘能爆發</code>＋<code>冰河</code>＋<code>冰冷專精</code>｜<code>寒霜爆</code>：<code>強力曝曬</code>＋<code>增幅光環 II</code>＋<code>疾速施法 II</code>＋<code>長引線 II</code>
          <br>• 位移技：<code>風切突刺</code>（<code>疾速攻擊 II＋冷卻時間恢復 II＋增幅光環 II＋效率 II</code>）
        </li>
        <li><strong>光環與戰旗（武器組 II 精魂配置）</strong>：<img class="poe-ic" src="./icons/skill_holyflame.webp" alt=""><code>連結：聖焰</code>（<code>火焰專精＋效率 II＋疾速施法 II＋延長持續時間 II</code>）；時序權杖 <code>瞬息</code>（掛 <code>活力 II＋清晰</code> 最省精魂）；<img class="poe-ic" src="./icons/skill_blasphemy.webp" alt=""><code>瀆神＋元素要害＋儀式詛咒＋增幅光環 II</code>；<strong><code>卡爾葛之律</code>（6 連）</strong>：<code>延長持續時間 II</code>＋<code>冷卻時間恢復 II</code>＋<code>增幅光環 II</code>＋<code>感電</code>＋<strong><code>放大增幅</code></strong>（⚠️ 勿串 <code>超載增幅</code> 會反感電自己！）。</li>
        <li><strong>侍從寶石（免費 6 連）</strong>：<img class="poe-ic" src="./icons/skill_shattering_palm.webp" alt=""><code>粉碎之掌</code>＋<code>巨大召喚物</code>＋<code>近身戰 II</code>＋<code>元素武裝 II</code>＋<strong><code>豢養狂熱 II</code></strong>（⚠️ <code>召喚侍從</code> 屬昇華技，無法直接敲寶石匠稜鏡；武器組 I 嚴禁勾選常駐光環以免切手精魂紅字）。</li>
        <li><strong>Lv 90+ 昇華與天賦進階</strong>：4 昇華完畢點出 <strong><code>榮譽附體 → 宣誓者</code></strong>；後續天賦點依序走 <strong><code>水晶化免疫</code> → <code>心心向榮</code> → <code>寶石愛好者</code></strong>（2 珠寶洞已對標惡魔貓 Lv 97，不需多花 5+ 點硬繞第 3 洞；等換 <code>殞落之形</code> 再把 <code>霸體</code> 點回）。</li>
      </ul>
    </div>
  </div>
</section>

<section class="view" id="view-build-pitfalls">
  <div class="card danger">
    <h2>🛡️ 侍從流派 12 大避坑鐵律（買裝前必看，絕不花冤枉錢）</h2>
    <div class="grid-2">
      <ul class="clean">
        <li><strong>1. 囚神杵必先第 4 章鐵砧敲 2 次</strong>變 37–76 冰點再瓦；沒敲只有 10–20 物傷。</li>
        <li><strong>2. 瓦囚神杵別盲追 3 孔</strong>：頂瓦是 <code>+8% 攻速</code>（勝過多 1 孔 +5% 攻速）。</li>
        <li><strong>3. 前期衝力到 500+、破 800 力別買天價 <code>%力量</code></strong>（INC 已稀釋，轉追點傷／攻速／額外傷）。</li>
        <li><strong>4. 低配別花 35C 買 <code>仁</code></strong>：高傷加工<code>指揮官劍</code>就夠撐到 78 直上<code>帝國之劍</code>，先買<code>受祈聖君</code>！</li>
        <li><strong>5. 嚴禁買 <code>雜響權杖</code> 或帶蚊子同伴</strong>：召出的小弟會搶走 <code>連結：聖焰</code>。</li>
        <li><strong>6. 別買 <code>+召喚物等級</code> 或 <code>+近戰寶石等級</code> 項鍊</strong>（對侍從幾乎無效／1.0 BUG）。</li>
      </ul>
      <ul class="clean">
        <li><strong>7. 無爆傷別硬撐暴率</strong>：零爆傷下 10% 暴率僅 ~10% more，性價比極低。</li>
        <li><strong>8. 別戴 <code>獻祭之心</code></strong>：點傷權杖多 +100 精魂還不自扣 4% 血。</li>
        <li><strong>9. 穿 <code>綺夢</code> 必補火抗</strong>（內建 -10% 火抗；你已溢抗 +34% 沒問題）。</li>
        <li><strong>10. 裝雙 <code>庫勒馬克之指</code> 會縮存在範圍</strong>，必用黃珠寶補回，否則侍從飛出去斷光環傷害腰斬。</li>
        <li><strong>11. 洗昇華前必把侍從裝備全脫光</strong>！</li>
        <li><strong>12. 別花 70D 買 <code>蒼白君主的號令</code></strong>（貧血回滿實測疑似未實裝）；有<code>均衡之符</code>後買 <code>200 敏/智＋精魂</code> 裝同效省超大錢。</li>
      </ul>
    </div>
  </div>
</section>

</main>

<div id="toast">已複製到剪貼簿！</div>

<script>
const CATALOG = {catalog_json};
const ATLAS = {atlas_json};
const REGEX_DAILY_SELF = {regex_daily_self_json};
const REGEX_TABLETS = {regex_tablets_json};
const REGEX_MAPS = {regex_maps_json};
const TRADE2_BASE = "{TRADE2_BASE}";
const SQUIRE_GEAR = {squire_gear_json};

const SUBTABS = {{
  game: [
    {{ id: "game-basics", label: "🖼️ 圖示速查＆塗油" }},
    {{ id: "game-regex",  label: "📋 1.0 一鍵正則" }},
    {{ id: "game-tools",  label: "🧰 倉庫分類＆工具" }},
  ],
  season: [
    {{ id: "season-atlas",   label: "🗺️ 輿圖天賦 0→75" }},
    {{ id: "season-farm",    label: "💰 刷通貨＆核平區" }},
    {{ id: "season-regions", label: "🧭 八方位＆三大師" }},
  ],
  build: [
    {{ id: "build-gear",     label: "🛒 推薦裝備＆拍賣" }},
    {{ id: "build-play",     label: "💥 15倍手法＆武器組" }},
    {{ id: "build-pitfalls", label: "🛡️ 12大避坑鐵律" }},
  ],
}};

const PHASE_COLORS = {{ 0: "#334155", 1: "#f59e0b", 2: "#10b981", 3: "#a855f7", 4: "#64748b" }};
const PHASE_LABELS = {{ 0: "可選小點", 1: "階段 1（1–10點）", 2: "階段 2（11–22點）", 3: "階段 3（23–39點）", 4: "階段 4（40–75點）" }};

let curGame = CATALOG.games[0].id;
let curSeason = CATALOG.games[0].seasons[0].id;
let curBuild = CATALOG.games[0].seasons[0].builds[0].id;
let curScope = localStorage.getItem("poe2_scope_v2") || "season";
let curView = localStorage.getItem("poe2_view_v2") || "season-atlas";

const atlasKey = () => `guide_${{curGame}}_${{curSeason}}_atlas_v1`;

// Migrate v1 progress seamlessly if present
if (!localStorage.getItem(atlasKey()) && localStorage.getItem("poe2_atlas_done_v1")) {{
  localStorage.setItem(atlasKey(), localStorage.getItem("poe2_atlas_done_v1"));
}}

let checkedAtlas = new Set(JSON.parse(localStorage.getItem(atlasKey()) || "[]"));
let activePhaseFilter = "all";
let activeGearFilter = "all";
let selectedNodeId = "43159";

function saveState() {{
  localStorage.setItem(atlasKey(), JSON.stringify([...checkedAtlas]));
}}

function toast(msg) {{
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window._t);
  window._t = setTimeout(() => el.classList.remove("show"), 1800);
}}

function copyText(txt, label) {{
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(txt).then(() => toast("✅ 已複製：" + label)).catch(() => fallbackCopy(txt, label));
  }} else {{
    fallbackCopy(txt, label);
  }}
}}
function fallbackCopy(txt, label) {{
  const ta = document.createElement("textarea");
  ta.value = txt; document.body.appendChild(ta); ta.select();
  document.execCommand("copy"); document.body.removeChild(ta);
  toast("✅ 已複製：" + label);
}}

// Populate 3-tier dropdowns
function renderHierarchySelectors() {{
  const selG = document.getElementById("selGame");
  const selS = document.getElementById("selSeason");
  const selB = document.getElementById("selBuild");

  selG.innerHTML = CATALOG.games.map(g => `<option value="${{g.id}}">${{g.name}}</option>`).join("");
  selG.value = curGame;
  const gObj = CATALOG.games.find(g => g.id === curGame) || CATALOG.games[0];

  selS.innerHTML = gObj.seasons.map(s => `<option value="${{s.id}}">${{s.name}} (${{s.patch}})</option>`).join("");
  if (!gObj.seasons.some(s => s.id === curSeason)) curSeason = gObj.seasons[0].id;
  selS.value = curSeason;
  const sObj = gObj.seasons.find(s => s.id === curSeason) || gObj.seasons[0];

  selB.innerHTML = sObj.builds.map(b => `<option value="${{b.id}}">${{b.short}}（${{b.char}}）</option>`).join("");
  if (!sObj.builds.some(b => b.id === curBuild)) curBuild = sObj.builds[0].id;
  selB.value = curBuild;

  document.getElementById("updatedTag").textContent = "更新：" + sObj.updated;
}}

document.getElementById("selGame").addEventListener("change", e => {{
  curGame = e.target.value; renderHierarchySelectors(); setScope("game");
}});
document.getElementById("selSeason").addEventListener("change", e => {{
  curSeason = e.target.value; renderHierarchySelectors(); setScope("season");
}});
document.getElementById("selBuild").addEventListener("change", e => {{
  curBuild = e.target.value; renderHierarchySelectors(); setScope("build");
}});

// Scope & Subtab Navigation
function setScope(scope, targetView) {{
  curScope = SUBTABS[scope] ? scope : "season";
  document.querySelectorAll(".scope-btn").forEach(b => b.classList.toggle("active", b.dataset.scope === curScope));
  const subs = SUBTABS[curScope];
  const nextView = (targetView && subs.some(s => s.id === targetView)) ? targetView : subs[0].id;
  const subNav = document.getElementById("subNav");
  subNav.innerHTML = subs.map(s => `<button class="sub-btn ${{s.id === nextView ? "active" : ""}}" data-view="${{s.id}}">${{s.label}}</button>`).join("");
  subNav.querySelectorAll(".sub-btn").forEach(b => b.addEventListener("click", () => setView(b.dataset.view)));
  setView(nextView);
  localStorage.setItem("poe2_scope_v2", curScope);
}}

function setView(viewId) {{
  curView = viewId;
  closeMobileDrawer();
  document.querySelectorAll(".sub-btn").forEach(b => b.classList.toggle("active", b.dataset.view === viewId));
  document.querySelectorAll(".view").forEach(v => v.classList.toggle("active", v.id === "view-" + viewId));
  localStorage.setItem("poe2_view_v2", viewId);
}}

document.querySelectorAll(".scope-btn").forEach(btn => {{
  btn.addEventListener("click", () => setScope(btn.dataset.scope));
}});

// Atlas SVG & Checklist
const nodeById = Object.fromEntries(ATLAS.nodes.map(n => [n.id, n]));
function renderAtlasSvg() {{
  const svg = document.getElementById("atlasSvg");
  const ns = "http://www.w3.org/2000/svg";
  svg.innerHTML = "";

  const defs = document.createElementNS(ns, "defs");
  const eg = document.createElementNS(ns, "g");
  ATLAS.edges.forEach(([a, b]) => {{
    const na = nodeById[a], nb = nodeById[b];
    if (!na || !nb) return;
    const line = document.createElementNS(ns, "line");
    line.setAttribute("x1", na.x); line.setAttribute("y1", na.y);
    line.setAttribute("x2", nb.x); line.setAttribute("y2", nb.y);
    const bothDone = (na.isStart || checkedAtlas.has(a)) && (nb.isStart || checkedAtlas.has(b));
    line.setAttribute("stroke", bothDone ? "#34d399" : "#2c364d");
    line.setAttribute("stroke-width", bothDone ? "24" : "14");
    line.setAttribute("stroke-opacity", bothDone ? "0.95" : "0.75");
    eg.appendChild(line);
  }});
  svg.appendChild(defs);
  svg.appendChild(eg);

  const ng = document.createElementNS(ns, "g");
  ATLAS.nodes.forEach(n => {{
    const g = document.createElementNS(ns, "g");
    g.setAttribute("class", "atlas-node");
    const done = checkedAtlas.has(n.id);
    const isSel = n.id === selectedNodeId;
    const r = n.isStart ? 78 : (n.isMulti ? 74 : (n.isSmall ? 44 : 64));
    const col = n.isStart ? "#e5bd6c" : (done ? "#10b981" : (PHASE_COLORS[n.phase] || "#475569"));

    if (n.isMulti) {{
      const rect = document.createElementNS(ns, "rect");
      rect.setAttribute("x", n.x - r * 0.92); rect.setAttribute("y", n.y - r * 0.92);
      rect.setAttribute("width", r * 1.84); rect.setAttribute("height", r * 1.84);
      rect.setAttribute("rx", 22);
      rect.setAttribute("fill", done ? "#064e3b" : "#111622");
      rect.setAttribute("stroke", isSel ? "#ffffff" : col);
      rect.setAttribute("stroke-width", isSel ? "30" : "20");
      g.appendChild(rect);
    }} else {{
      const c = document.createElementNS(ns, "circle");
      c.setAttribute("class", "ring");
      c.setAttribute("cx", n.x); c.setAttribute("cy", n.y); c.setAttribute("r", r);
      c.setAttribute("fill", n.isStart ? "#3b2c12" : (done ? "#064e3b" : "#111622"));
      c.setAttribute("stroke", isSel ? "#ffffff" : col);
      c.setAttribute("stroke-width", isSel ? "30" : "18");
      g.appendChild(c);
    }}

    // Official PoE2 Atlas Passive icon inside every non-start node!
    if (n.icon && !n.isStart) {{
      const cid = "clip-" + n.id;
      const cp = document.createElementNS(ns, "clipPath");
      cp.setAttribute("id", cid);
      if (n.isMulti) {{
        const cr = document.createElementNS(ns, "rect");
        cr.setAttribute("x", n.x - r * 0.78); cr.setAttribute("y", n.y - r * 0.78);
        cr.setAttribute("width", r * 1.56); cr.setAttribute("height", r * 1.56);
        cr.setAttribute("rx", 16);
        cp.appendChild(cr);
      }} else {{
        const cc = document.createElementNS(ns, "circle");
        cc.setAttribute("cx", n.x); cc.setAttribute("cy", n.y); cc.setAttribute("r", r * 0.82);
        cp.appendChild(cc);
      }}
      defs.appendChild(cp);

      const img = document.createElementNS(ns, "image");
      img.setAttribute("href", n.icon);
      img.setAttribute("x", n.x - r * 0.84);
      img.setAttribute("y", n.y - r * 0.84);
      img.setAttribute("width", r * 1.68);
      img.setAttribute("height", r * 1.68);
      img.setAttribute("clip-path", `url(#${{cid}})`);
      img.setAttribute("opacity", done ? "0.45" : "0.95");
      img.setAttribute("pointer-events", "none");
      g.appendChild(img);
    }}

    if (n.isStart || done) {{
      const t = document.createElementNS(ns, "text");
      t.setAttribute("x", n.x); t.setAttribute("y", n.y + 20);
      t.setAttribute("text-anchor", "middle");
      t.setAttribute("fill", done ? "#a7f3d0" : "#fde68a");
      t.setAttribute("font-size", n.isStart ? "52" : "60");
      t.setAttribute("font-weight", "900");
      t.textContent = n.isStart ? "起" : "✓";
      g.appendChild(t);
    }} else if (n.step) {{
      // Crisp step number badge at top-right of the official icon
      const bx = n.x + r * 0.68, by = n.y - r * 0.68;
      const bc = document.createElementNS(ns, "circle");
      bc.setAttribute("cx", bx); bc.setAttribute("cy", by); bc.setAttribute("r", 34);
      bc.setAttribute("fill", col);
      bc.setAttribute("stroke", "#0b0d12");
      bc.setAttribute("stroke-width", "10");
      g.appendChild(bc);

      const bt = document.createElementNS(ns, "text");
      bt.setAttribute("x", bx); bt.setAttribute("y", by + 13);
      bt.setAttribute("text-anchor", "middle");
      bt.setAttribute("fill", "#0b0d12");
      bt.setAttribute("font-size", "36");
      bt.setAttribute("font-weight", "900");
      bt.textContent = String(n.step);
      g.appendChild(bt);
    }}

    // Explicit 1/2/3 choice badge at top-left for multi-choice nodes (always visible!)
    if (n.choiceIdx) {{
      const cx = n.x - r * 0.72, cy = n.y - r * 0.72;
      const bw = 96, bh = 62;
      const cr = document.createElementNS(ns, "rect");
      cr.setAttribute("x", cx - bw / 2); cr.setAttribute("y", cy - bh / 2);
      cr.setAttribute("width", bw); cr.setAttribute("height", bh);
      cr.setAttribute("rx", 16);
      cr.setAttribute("fill", "#10b981");
      cr.setAttribute("stroke", "#0b0d12");
      cr.setAttribute("stroke-width", "10");
      g.appendChild(cr);

      const ct = document.createElementNS(ns, "text");
      ct.setAttribute("x", cx); ct.setAttribute("y", cy + 15);
      ct.setAttribute("text-anchor", "middle");
      ct.setAttribute("fill", "#052e16");
      ct.setAttribute("font-size", "40");
      ct.setAttribute("font-weight", "900");
      ct.textContent = "選" + String(n.choiceIdx);
      g.appendChild(ct);
    }}

    // 2-line dark pill beneath every main node: Line 1 = official in-game name, Line 2 = plain-Chinese choice/effect
    if (!n.isSmall && !n.isStart) {{
      const line1 = n.name;
      const line2 = n.choiceIdx ? `選${{n.choiceIdx}}：${{n.short || ""}}` : (n.short || "");
      const maxLen = Math.max(line1.length, line2.length * 0.88);
      const pillW = Math.min(360, Math.max(210, Math.round(maxLen * 36 + 34)));
      const pillH = 84;
      const pillY = n.y + r + 6;
      const bgRect = document.createElementNS(ns, "rect");
      bgRect.setAttribute("x", n.x - pillW / 2);
      bgRect.setAttribute("y", pillY);
      bgRect.setAttribute("width", pillW);
      bgRect.setAttribute("height", pillH);
      bgRect.setAttribute("rx", 16);
      bgRect.setAttribute("class", "node-pill" + (n.choiceIdx ? " multi" : "") + (isSel ? " sel" : (done ? " done" : "")));
      g.appendChild(bgRect);

      const lbl1 = document.createElementNS(ns, "text");
      lbl1.setAttribute("x", n.x);
      lbl1.setAttribute("y", pillY + 36);
      lbl1.setAttribute("text-anchor", "middle");
      lbl1.setAttribute("class", "node-label" + (line1.length >= 7 ? " long" : "") + (isSel ? " sel" : (done ? " done" : "")));
      lbl1.textContent = line1;
      g.appendChild(lbl1);

      const isCore = [23851, 59620, 52081, 58273, 29194, 23554, 56668, 46509, 1621].includes(Number(n.id));
      const lbl2 = document.createElementNS(ns, "text");
      lbl2.setAttribute("x", n.x);
      lbl2.setAttribute("y", pillY + 71);
      lbl2.setAttribute("text-anchor", "middle");
      lbl2.setAttribute("class", "node-label sub" + (n.choiceIdx ? " choice" : (isCore ? " core" : "")));
      lbl2.textContent = line2.length > 13 ? line2.slice(0, 12) + "…" : line2;
      g.appendChild(lbl2);
    }}

    g.addEventListener("click", () => {{
      selectedNodeId = n.id;
      renderAtlasSvg();
      renderDetail(n.id);
      openMobileDrawer();
    }});
    g.addEventListener("dblclick", () => {{ if (!n.isStart && n.step) toggleAtlasNode(n.id); }});
    ng.appendChild(g);
  }});
  svg.appendChild(ng);
}}

let svgZoomed = window.innerWidth <= 680;
function applySvgZoom() {{
  const sc = document.getElementById("svgScroll");
  const btn = document.getElementById("zoomBtn");
  sc.classList.toggle("zoomed", svgZoomed);
  btn.classList.toggle("active", svgZoomed);
  btn.textContent = svgZoomed ? "🔍 大字檢視：開（點此切全景）" : "🗺️ 全景檢視（點此放大看中文）";
  if (svgZoomed) {{
    requestAnimationFrame(() => {{
      sc.scrollLeft = Math.max(0, (sc.scrollWidth - sc.clientWidth) / 2);
    }});
  }}
}}
function toggleSvgZoom() {{
  svgZoomed = !svgZoomed;
  applySvgZoom();
}}

function openMobileDrawer() {{
  if (window.innerWidth <= 880) {{
    document.getElementById("atlasDetail").classList.add("mobile-open");
    document.getElementById("atlasBackdrop").classList.add("open");
  }}
}}
function closeMobileDrawer() {{
  document.getElementById("atlasDetail").classList.remove("mobile-open");
  document.getElementById("atlasBackdrop").classList.remove("open");
}}

function renderDetail(id) {{
  const n = nodeById[id];
  if (!n) return;
  const done = checkedAtlas.has(id);
  const el = document.getElementById("atlasDetail");
  const statsHtml = n.stats.length ? `<ul class="detail-list">${{n.stats.map(s => `<li>${{s}}</li>`).join("")}}</ul>` : "";
  const varHtml = n.variants.length
    ? `<div style="margin-top:10px;"><div class="muted" style="font-weight:700;margin-bottom:6px;">遊戲內選項編號（可隨時免費切換）：</div><div style="display:flex;flex-direction:column;gap:6px;">${{n.variants.map((v, i) => {{
        const num = i + 1;
        const isRec = n.choiceIdx === num;
        return `<div style="display:flex;gap:8px;align-items:flex-start;padding:7px 9px;border-radius:8px;border:1px solid ${{isRec ? 'rgba(16,185,129,0.75)' : 'rgba(148,163,184,0.2)'}};background:${{isRec ? 'rgba(16,185,129,0.16)' : 'rgba(15,23,42,0.55)'}};">
          <span style="flex:0 0 auto;min-width:26px;height:26px;border-radius:6px;display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:0.9rem;background:${{isRec ? '#10b981' : '#334155'}};color:${{isRec ? '#052e16' : '#e2e8f0'}};">${{num}}</span>
          <div style="font-size:0.86rem;line-height:1.45;color:${{isRec ? '#ecfdf5' : '#cbd5e1'}};">${{isRec ? '<strong style="color:#6ee7b7;">★ 推薦選此項：</strong>' : ''}}${{v}}</div>
        </div>`;
      }}).join("")}}</div></div>`
    : "";
  const recVarText = (n.choiceIdx && n.variants[n.choiceIdx - 1]) ? n.variants[n.choiceIdx - 1] : "";
  const choiceHtml = n.choiceIdx
    ? `<div class="detail-choice">
         <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px;">
           <span style="display:inline-flex;align-items:center;justify-content:center;padding:2px 10px;border-radius:6px;background:#10b981;color:#052e16;font-weight:900;font-size:0.95rem;">推薦選 ${{n.choiceIdx}}</span>
           <span>${{n.short || ""}}</span>
         </div>
         ${{recVarText ? `<div style="font-size:0.86rem;color:#ecfdf5;font-weight:600;line-height:1.5;">遊戲內原文：${{recVarText}}</div>` : ""}}
       </div>`
    : (n.choice ? `<div class="detail-choice">★ 推薦選法：${{n.choice}}</div>` : "");
  const stepBadge = n.step
    ? `<span class="tag p${{n.phase}}">第 ${{n.step}} 步 • ${{PHASE_LABELS[n.phase]}}</span>`
    : `<span class="tag">${{n.isStart ? "輿圖起點（免點數）" : "傳奇地圖可選小點"}}</span>`;
  const toggleBtn = n.step
    ? `<button class="btn-sm ${{done ? "active" : ""}}" style="margin-top:10px;width:100%;padding:10px;font-size:0.92rem;" onclick="toggleAtlasNode('${{n.id}}')">${{done ? "✅ 已點完（點此取消）" : "☐ 標記這一點已點完"}}</button>`
    : "";

  el.innerHTML = `
    <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
      ${{stepBadge}}
      ${{n.isMulti ? '<span class="tag" style="color:#6ee7b7;border-color:rgba(16,185,129,0.45);">可隨時免費切換</span>' : ''}}
      <button class="detail-close" onclick="closeMobileDrawer()">✕ 關閉</button>
    </div>
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
      ${{n.icon ? `<img class="atlas-ic-round" style="width:44px;height:44px;flex:0 0 44px;" src="${{n.icon}}" alt="">` : ''}}
      <div>
        <div class="detail-title" style="margin:0;display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
          <span>${{n.name}}</span>
          ${{n.choiceIdx ? `<span style="padding:2px 9px;border-radius:6px;background:#10b981;color:#052e16;font-size:0.88rem;font-weight:900;">選 ${{n.choiceIdx}}</span>` : ''}}
        </div>
        <div class="muted">${{n.short || ""}}</div>
      </div>
    </div>
    ${{choiceHtml}}
    <div class="detail-tip">${{n.tip}}</div>
    ${{statsHtml}}
    ${{varHtml}}
    ${{toggleBtn}}
  `;
}}

function toggleAtlasNode(id) {{
  if (checkedAtlas.has(id)) checkedAtlas.delete(id);
  else checkedAtlas.add(id);
  saveState(); updateAtlasUI();
}}

function markPhase(maxPhase) {{
  ATLAS.nodes.forEach(n => {{ if (n.step && n.phase <= maxPhase) checkedAtlas.add(n.id); }});
  saveState(); updateAtlasUI();
  toast("✅ 已勾選階段 1～" + maxPhase + " 天賦");
}}

function resetAtlas() {{
  checkedAtlas.clear(); saveState(); updateAtlasUI();
  toast("已重置輿圖天賦勾選進度");
}}

function setPhaseFilter(pf, btn) {{
  activePhaseFilter = pf;
  document.querySelectorAll("[data-pf]").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  renderChecklist();
}}

function renderChecklist() {{
  const q = (document.getElementById("atlasSearch").value || "").trim().toLowerCase();
  const list = ATLAS.nodes
    .filter(n => n.step > 0)
    .sort((a, b) => a.step - b.step)
    .filter(n => activePhaseFilter === "all" || (activePhaseFilter === "multi" ? Boolean(n.choiceIdx) : String(n.phase) === activePhaseFilter))
    .filter(n => {{
      if (!q) return true;
      const hay = ((n.short || "") + " " + n.name + " " + (n.choice || "") + " " + n.tip + " " + n.stats.join(" ") + " " + n.variants.join(" ")).toLowerCase();
      return hay.includes(q);
    }});

  const box = document.getElementById("atlasChecklist");
  box.innerHTML = list.map(n => {{
    const done = checkedAtlas.has(n.id);
    const bg = PHASE_COLORS[n.phase];
    return `
      <div class="step-item ${{done ? "done" : ""}}" onclick="selectedNodeId='${{n.id}}';renderAtlasSvg();renderDetail('${{n.id}}');openMobileDrawer();">
        <input class="step-chk" type="checkbox" ${{done ? "checked" : ""}} onclick="event.stopPropagation();toggleAtlasNode('${{n.id}}')">
        <span class="step-num" style="background:${{bg}}">${{n.step}}</span>
        ${{n.icon ? `<img class="atlas-ic-round" src="${{n.icon}}" alt="">` : ""}}
        <div class="step-body">
          <div class="step-name">
            ${{n.name}}
            ${{n.choiceIdx ? `<span class="tag" style="font-size:0.84rem;padding:2px 9px;margin-left:5px;background:#10b981;color:#052e16;border-color:#10b981;font-weight:900;">選 ${{n.choiceIdx}}</span>` : (n.isMulti ? '<span class="tag" style="font-size:0.78rem;padding:2px 7px;margin-left:4px;color:#6ee7b7;">多選可換</span>' : '')}}
            <span class="muted" style="font-weight:600;font-size:0.86rem;margin-left:4px;">— ${{n.short || ""}}</span>
          </div>
          ${{n.choiceIdx && n.variants[n.choiceIdx - 1] ? `<div class="step-choice">★ 選 ${{n.choiceIdx}} 原文：${{n.variants[n.choiceIdx - 1]}}</div>` : (n.choice ? `<div class="step-choice">★ ${{n.choice}}</div>` : "")}}
          <div class="step-tip">${{n.tip}}</div>
        </div>
      </div>
    `;
  }}).join("") || '<div class="muted" style="padding:12px;">找不到符合的天賦節點。</div>';
}}

function updateAtlasUI() {{
  const cnt = checkedAtlas.size;
  document.getElementById("atlasCount").textContent = cnt;
  document.getElementById("atlasBar").style.width = Math.min(100, (cnt / 75) * 100) + "%";
  renderAtlasSvg(); renderDetail(selectedNodeId); renderChecklist();
}}
document.getElementById("atlasSearch").addEventListener("input", renderChecklist);

function renderRegex(arr, targetId) {{
  const box = document.getElementById(targetId);
  box.innerHTML = arr.map(([title, code, note, icon]) => `
    <div class="regex-card">
      <div class="regex-head">
        <span class="regex-title" style="display:inline-flex;align-items:center;gap:7px;">${{icon ? `<img class="poe-ic md" style="margin:0;" src="${{icon}}" alt="">` : ""}}${{title}}</span>
        <button class="copy-btn" onclick="copyText(this.dataset.code, this.dataset.label)" data-code="${{code.replace(/"/g, '&quot;')}}" data-label="${{title}}">📋 一鍵複製</button>
      </div>
      <code class="regex-code">${{code.replace(/</g, '&lt;')}}</code>
      <div class="muted" style="margin-top:5px;">${{note}}</div>
    </div>
  `).join("");
}}

function setGearFilter(gf, btn) {{
  activeGearFilter = gf;
  document.querySelectorAll("[data-gf]").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  renderGearCards();
}}

function renderGearCards() {{
  const box = document.getElementById("gearGrid");
  const list = SQUIRE_GEAR.filter(g => activeGearFilter === "all" || g.stage === activeGearFilter);
  box.innerHTML = list.map(g => `
    <article class="gear-card">
      <div class="gear-top">
        <div class="gear-head-row">
          ${{g.icon ? `<div class="poe-slot"><img src="${{g.icon}}" alt=""></div>` : ""}}
          <div style="min-width:0;">
            <div class="gear-name">${{g.name}}</div>
            <div class="gear-slot">${{g.slot}} • <span class="price">${{g.priceHint}}</span></div>
          </div>
        </div>
        <span class="tag ${{g.badgeClass}}">${{g.badge}}</span>
      </div>
      <div class="gear-filters">
        ${{g.filters.map(f => `<span class="gear-chip">✓ ${{f}}</span>`).join("")}}
      </div>
      <div class="gear-higher"><strong>📈 數值越高越好：</strong>${{g.higherBetter}}</div>
      <div class="gear-note">💡 ${{g.note}}</div>
      <a class="trade-btn" href="${{TRADE2_BASE}}${{g.searchId}}" target="_blank" rel="noopener">🛒 前往交易站查詢（已設好詞綴） ↗</a>
    </article>
  `).join("");
}}

async function loadDailyReport() {{
  const box = document.getElementById("dailyReportBody");
  const tag = document.getElementById("dailyDateTag");
  try {{
    const res = await fetch("./daily_report.json?t=" + Date.now());
    if (!res.ok) throw new Error("no report");
    const d = await res.json();
    tag.textContent = (d.date || "最新") + (d.level ? " • Lv " + d.level : "");
    const statsHtml = d.stats ? `<div class="stat-bar" style="margin:6px 0 8px;">${{Object.entries(d.stats).map(([k,v]) => `<div class="stat-cell"><div class="stat-k">${{k}}</div><div class="stat-v">${{v}}</div></div>`).join("")}}</div>` : "";
    const listHtml = (arr) => arr && arr.length ? `<ul class="clean">${{arr.map(x => `<li>${{x}}</li>`).join("")}}</ul>` : "";
    box.innerHTML = `
      <div style="font-weight:700;color:#f8fafc;margin-bottom:6px;">${{d.summary || ""}}</div>
      ${{statsHtml}}
      ${{d.skills_check && d.skills_check.length ? `<div class="daily-sec"><div class="daily-sec-title">🔮 技能串與精魂健檢</div>${{listHtml(d.skills_check)}}</div>` : ""}}
      ${{d.squire_check && d.squire_check.length ? `<div class="daily-sec"><div class="daily-sec-title">🛡️ 侍從裝備與符文健檢</div>${{listHtml(d.squire_check)}}</div>` : ""}}
      ${{d.today_actions && d.today_actions.length ? `<div class="daily-sec"><div class="daily-sec-title">🎯 現階段優先調整</div>${{listHtml(d.today_actions)}}</div>` : ""}}
    `;
  }} catch (e) {{
    box.innerHTML = `<div class="muted">尚未產生健檢報表；有需要隨時叫我重掃角色即可更新於此。</div>`;
  }}
}}

// Support deep-linking via ?view=game-basics (or ?scope=game&view=game-basics)
const urlParams = new URLSearchParams(window.location.search);
const paramView = urlParams.get("view");
if (paramView) {{
  for (const [sc, arr] of Object.entries(SUBTABS)) {{
    if (arr.some(x => x.id === paramView)) {{
      curScope = sc;
      curView = paramView;
      break;
    }}
  }}
}}

const FS_KEY = "poe2_guide_fs_v1";
function setFontScale(sz) {{
  const valid = ["md", "lg", "xl"].includes(sz) ? sz : "lg";
  document.documentElement.setAttribute("data-fs", valid);
  document.querySelectorAll(".fs-btn").forEach(b => b.classList.toggle("active", b.dataset.fs === valid));
  try {{ localStorage.setItem(FS_KEY, valid); }} catch {{}}
}}
try {{ setFontScale(localStorage.getItem(FS_KEY) || "lg"); }} catch {{ setFontScale("lg"); }}

// Init
renderHierarchySelectors();
setScope(curScope, curView);
applySvgZoom();
updateAtlasUI();
renderRegex(REGEX_DAILY_SELF, "regexDailySelf");
renderRegex(REGEX_TABLETS, "regexTablets");
renderRegex(REGEX_MAPS, "regexMaps");
renderGearCards();
loadDailyReport();
</script>
<footer style="max-width:1280px;margin:18px auto 32px;padding:14px 16px;border-top:1px solid var(--border);color:var(--muted);font-size:0.84rem;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:center;">
  <div>PoE2 1.0 瓦爾克拉斯征服者互動攻略手冊（MIT Open Source）• 致謝 <strong>惡魔貓 DevilCat</strong> 流派與輿圖實測分享</div>
  <div style="display:flex;gap:12px;">
    <a href="https://github.com/crazydb911/poe2-guide" target="_blank" rel="noopener">GitHub 原始碼</a>
    <a href="https://github.com/crazydb911/poe2-guide/issues" target="_blank" rel="noopener">回報勘誤 / 建議</a>
  </div>
</footer>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(HTML)
print(f"REBUILT {OUT_HTML} ({len(HTML):,} bytes)")
