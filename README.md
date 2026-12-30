# PoE2 1.0 瓦爾克拉斯征服者｜開源互動攻略手冊

[![GitHub Pages](https://img.shields.io/badge/線上互動攻略-Live_Site-e5bd6c?style=for-the-badge)](https://crazydb911.github.io/poe2-guide/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981?style=for-the-badge)](./LICENSE)

繁體中文 **Path of Exile 2 (1.0 Conquerors of Wraeclast)** 單頁互動實戰攻略手冊，純靜態 HTML/SVG，支援電腦與手機 PWA 加入主畫面，所有進度儲存於瀏覽器 `localStorage`。

👉 **立即使用線上版**：https://crazydb911.github.io/poe2-guide/

---

## ✨ 核心功能

- **🗺️ 1.0 異界主輿圖 `0 → 75` 互動 SVG 天賦樹**
  - 採用遊戲官方 1.0 繁中節點座標與圖示，支援點擊勾選、階段 1/2/3 一鍵勾選、全景／大字檢視切換。
  - **全部 30 顆多選節點直接顯示 `選1 / 選2 / 選3` 徽章**：圖面左上角翠綠徽章、底部簡稱 `[1]/[2]/[3]`、詳情卡遊戲內原順序高亮、以及「**🔢 只看多選 1/2/3**」一鍵速查模式，照點零迷路。
  - 內建**燃燒豐碑前置解鎖提醒**（西側／東側謎團密室 → 任務版 Lv 74 灰燼仲裁者）。
- **📋 八大碑牌 & 換界石正則庫（一鍵複製）**
  - 點擊直接複製倉庫搜尋正則，貼進遊戲內搜尋框秒篩高價深淵／祭祀／探險碑牌與肥圖。
- **💰 1.0 異界開荒打寶＆倉庫自動化指南**
  - 零課金倉庫親和性配置、山地產碑牌脫貧流程、譫妄 5 王解鎖塗油圖解、八方位與三大師速查。
- **⚔️ 斷罪驍騎「15 倍擊中粉碎掌・囚神杵侍從」流派實戰指南**
  - 致謝 **惡魔貓 DevilCat** 流派架構，整理低／中／高配升級路線、技能串、武器組 I/II 切換與打王手法。

---

## 🛠️ 本機自行建置與客製化

本專案不需 Node.js 或任何前端框架，僅需 Python 3.9+ 即可從單一資料檔重新建置整份 `index.html`：

```bash
git clone https://github.com/crazydb911/poe2-guide.git
cd poe2-guide
python src/build_poe2_handbook.py
```

執行後會根據 `src/poe2_atlas_1_0_tw.json` 與 `src/build_poe2_handbook.py` 內的路線設定重新生成根目錄的 `index.html`。

### 專案結構

```text
poe2-guide/
├── index.html                   # 建置產出的單頁互動攻略網站（GitHub Pages 入口）
├── manifest.json                # PWA 設定（支援手機加入主畫面）
├── apple-touch-icon.png         # App 圖示
├── icons/                       # 輿圖節點、通貨、碑牌與地形圖示
└── src/
    ├── build_poe2_handbook.py   # 靜態攻略網站生成器（含 0→75 路線與 30 顆多選編號）
    └── poe2_atlas_1_0_tw.json   # PoE2 1.0 官方繁中主輿圖節點資料
```

---

## 🙏 致謝與聲明

- 流派與 1.0 異界拓荒策略整理自 **惡魔貓 DevilCat**《流亡者典籍》與社群實測分享。
- *Path of Exile 2* 遊戲資產、名稱與圖示版權歸 Grinding Gear Games 所有，本專案僅供非營利社群攻略參考使用。
- 歡迎透過 [Issues](https://github.com/crazydb911/poe2-guide/issues) 或 PR 回報版本變動與勘誤！
