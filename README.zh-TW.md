# Agent skills

[English](README.md) · 繁體中文

我自己在用、信得過的 agent skill，集中放在這裡。每個 skill 放在 `skills/<名稱>/`，各有一份 `SKILL.md`，資料夾名稱就是 skill 名稱。

## 我的 skill

說明文件有英文與繁體中文兩版；你用哪種語言跟它說話，它就用哪種語言回覆。

| Skill | 用途 | 來源 |
| --- | --- | --- |
| [`brand-design-system`](skills/brand-design-system/) | 三種不同 Logo 概念、品牌定案、內嵌實際 Logo 的離線 HTML 設計系統、UI 基礎與元件、JSON tokens 及 ZIP。 | 自己寫的 |
| [`store-screenshots`](skills/store-screenshots/) | App Store 與 Google Play 上架圖：從程式碼找出使用者利益，先給你確認分鏡表才產圖，用 App 真實畫面產出商店規格尺寸，附檢查與評分，支援多語系。 | 改寫自 [adamlyttleapps](https://github.com/adamlyttleapps/claude-skill-aso-appstore-screenshots)，參考 [taste-skill](https://github.com/leonxlnx/taste-skill)、[shots](https://github.com/hypersocialinc/shots)、[store-screenshots](https://github.com/LeeHueeng/store-screenshots) |
| [`humanizer-zh`](skills/humanizer-zh/) | 把中文文字的 AI 味拿掉，寫給台灣讀者：49 種模式、全形標點、中國用語對照，加上機械檢查腳本。 | 以 [nagameTW/formosa-humanizer](https://github.com/nagameTW/formosa-humanizer) 為基礎，MIT |
| [`grill-me`](skills/grill-me/) | 開工前拷問計畫：重大與中等的決策都用選擇題問你，並追問每個答案帶來的影響，只有小事自己決定，值得記錄的才寫 ADR。 | 改寫自 Matt Pocock 的 [`grill-with-docs`](https://github.com/mattpocock/skills)，MIT |
| [`peer-review`](skills/peer-review/) | 把分支的改動分成規範和需求兩條線各自審查，換另一個 model 來審（先找 Antigravity，再找 Codex 或 Claude），需求從 GitHub issue 或 Azure DevOps work item 抓。 | 改寫自 Matt Pocock 的 [`code-review`](https://github.com/mattpocock/skills)，MIT |
| [`correct`](skills/correct/) | 找出 agent 在 repo 裡一犯再犯的錯，從最高層級下手讓它沒辦法再犯：架構、型別、錯誤訊息寫出修法的 lint、測試、agent hook，最後才是文件。每道新檢查都要證明擋得住一次真實的舊錯。 | 改寫自 Lauren Tan 的 [`correct`](https://github.com/cursor/plugins/tree/main/pstack/skills/correct)（pstack），MIT |
| [`web-validate`](skills/web-validate/) | 在真的瀏覽器裡檢查部署後的網頁、帶回截圖，公開網頁或需要登入的都行（有 passkey 的公司 SSO、帳號密碼）：你手動登入一次，agent 用那份 profile 的複本。先跑設定檢查，會幫你裝 agent-browser、帶你完成第一次登入。 | 自己寫的 |
| [`pr-evidence`](skills/pr-evidence/) | 把證據放進 GitHub PR：依改動性質選 GIF、改前改後截圖或 log，從 iOS 模擬器、Android 模擬器或瀏覽器錄影，轉成小 GIF，commit 到 PR 分支的 docs/pr/<PR 號>/ 嵌進說明，留在 repo 當紀錄。 | 自己寫的 |
| [`mobile-app-design`](skills/mobile-app-design/) | 把原生 iOS（SwiftUI）和 Android（Compose）App 當整體設計：產品說明、畫面地圖和流程、App 自己的視覺識別（避開被用到爛的預設風格，附配色檢查）、DESIGN.md 的 token 和元件、每個畫面每個狀態、各平台自己的慣例。 | 自己寫的 |
| [`mobile-layout-stability`](skills/mobile-layout-stability/) | 把 iOS 或 Android App 每個畫面的跳動找出來修好（skeleton 和內容不一致、控制項晚出現、清單跳、捲動位置跑掉），用載入中和載入完成的截圖比對證明。 | 自己寫的 |
| [`mobile-analytics`](skills/mobile-analytics/) | 消費者 iOS 和 Android App 在 Firebase／GA4 上的埋點與 dashboard 標準：兩平台共用一份埋點計畫（事件、隱私、指標定義）、從獲客到留存和營收的固定 dashboard、從零建立 Firebase／GA4／BigQuery 的清單、Sentry（或 Crashlytics）當機回報，加上檢查兩邊程式碼都照計畫埋的腳本。 | 改編自 [Accoil/product-tracking-skills](https://github.com/Accoil/product-tracking-skills)，MIT |
| [`mobile-cert-pinning`](skills/mobile-cert-pinning/) | 幫連自家後台的 iOS 和 Android App 做憑證綁定：綁憑證供應商可能用的所有根憑證（附 Cloudflare 清單），兩個平台共用一份清單；檢查腳本會抓出兩邊不一致、debug-overrides 的陷阱和快到期，每天核對線上憑證鏈，上架前一定做錯誤公鑰測試。也能檢查現有的 App。 | 自己寫的 |
| [`aso-score`](skills/aso-score/) | 照 AppTweak ASO Score 的邏輯幫 App Store 或 Google Play 商店頁打分數：每個項目亮紅黃綠燈，算出文字、視覺、細節子分數和總分（和 AppTweak 差不到 3 分），列出最值得改的三項並重算改完的分數，也檢查關鍵字欄位。 | 自己寫的 |
| [`app-store-release`](skills/app-store-release/) | iOS 統一發版流程（GitHub Actions）：合併進主線就發 TestFlight，打 `vX.Y` 標籤才送審。建置號用提交數，商店文字放在 repo、透過 App Store Connect API 寫入，送審前檢查沒過就不寫任何東西；只讀試跑在版本審核中也能安全使用。 | 自己寫的 |
| [`api-latency`](skills/api-latency/) | 讓使用者等的每個請求都在 1 秒內：找出時間花在哪（距離 × 接連查詢次數，很少是資料太多），後端與 App 的改法，附 Cloudflare Workers + D1 的來回次數量測工具。 | 自己寫的 |
| [`internal-platform-design`](skills/internal-platform-design/) | 給很多服務串接進來的內部平台（OpenObserve、Grafana、Langfuse 那類），不是一般消費者網站：服務是第一個維度（服務清單、別名規則、接入路徑）、標準推送與拉取整合、每頁底下同一層查詢、內建頁就是可複製的儀表板、每種狀態都設計（首次同步、沒資料不是 0、白話錯誤）、數字一致，再用獨立 PM 審查一輪輪打分到 8 分。 | 自己寫的 |

### 成品範例

**store-screenshots**：範例上架圖在搜尋結果裡的樣子，上排淺色、下排深色（示範用的假 App）。

![store-screenshots 範例](docs/images/store-screenshots-sheet-zh-TW.webp)

**grill-me**：讀過程式碼之後，在 Claude Code 選擇題介面裡問的一輪問題。

![grill-me 提問](docs/images/grill-me-question.webp)

## 收錄的 skill

原樣複製，保留各自的授權。taste-skill classics 都要點名才會執行（例如 `/minimalist-ui`），不會自動啟動。

| Skill | 用途 | 來源 |
| --- | --- | --- |
| [`ip-as-logo`](skills/ip-as-logo/) | 極簡、可愛、能直接當 logo 的吉祥物角色：先提三個方向，再產六張候選，角色從左下角探出來。 | [s1dashu/ip-as-logo-skill](https://github.com/s1dashu/ip-as-logo-skill) |
| [`humanizer`](skills/humanizer/) | 去除英文文字的 AI 寫作痕跡，依據維基百科「Signs of AI writing」。 | [blader/humanizer](https://github.com/blader/humanizer) |
| [`high-end-visual-design`](skills/high-end-visual-design/) | 沉穩精緻的介面：柔和對比、大量留白、彈性動畫。 | [taste-skill-classics](https://github.com/Leonxlnx/taste-skill-classics) |
| [`minimalist-ui`](skills/minimalist-ui/) | 編輯感的產品介面，色彩克制、結構俐落。 | taste-skill-classics |
| [`industrial-brutalist-ui`](skills/industrial-brutalist-ui/) | 硬派機械風：瑞士字體、強烈對比、實驗性版面。 | taste-skill-classics |
| [`gpt-taste`](skills/gpt-taste/) | 給 GPT 與 Codex 的嚴格版：版面變化、AIDA 結構、GSAP 動畫。 | taste-skill-classics |
| [`stitch-design-taste`](skills/stitch-design-taste/) | Google Stitch 用的規則，可另外匯出 `DESIGN.md`。 | taste-skill-classics |
| [`design-taste-frontend-v2-experimental`](skills/design-taste-frontend-v2-experimental/) | v2 之前的預設版本：單一檔案，用參數調整風格。 | taste-skill-classics |
| [`design-taste-frontend-v1`](skills/design-taste-frontend-v1/) | 最早的 taste-skill。 | taste-skill-classics |

### 成品範例

**ip-as-logo**（取自上游 repo）：

![ip-as-logo 範例](skills/ip-as-logo/assets/ip-as-logo-wall.webp)

**taste-skill classics**：同一份需求（Harbor，家庭共用的購物清單與晚餐規劃 App）分別用各 skill 做出的頁面，1440px 寬、前 1800px。這些頁面是為這份 README 做的，不是上游作者的作品。

<table>
<tr><td width="50%"><img src="docs/images/taste-high-end-visual-design.webp" alt="high-end-visual-design"><br><code>high-end-visual-design</code> · 沉穩精緻</td><td width="50%"><img src="docs/images/taste-minimalist-ui.webp" alt="minimalist-ui"><br><code>minimalist-ui</code> · 編輯感極簡</td></tr>
<tr><td width="50%"><img src="docs/images/taste-industrial-brutalist-ui.webp" alt="industrial-brutalist-ui"><br><code>industrial-brutalist-ui</code> · 硬派機械風</td><td width="50%"><img src="docs/images/taste-gpt-taste.webp" alt="gpt-taste"><br><code>gpt-taste</code> · GPT 嚴格版</td></tr>
<tr><td width="50%"><img src="docs/images/taste-stitch-design-taste.webp" alt="stitch-design-taste"><br><code>stitch-design-taste</code> · Stitch 設計系統</td><td width="50%"><img src="docs/images/taste-design-taste-frontend-v2-experimental.webp" alt="design-taste-frontend-v2-experimental"><br><code>design-taste-frontend-v2-experimental</code> · taste v2 實驗版</td></tr>
<tr><td width="50%"><img src="docs/images/taste-design-taste-frontend-v1.webp" alt="design-taste-frontend-v1"><br><code>design-taste-frontend-v1</code> · taste v1</td></tr>
</table>

## 安裝

```bash
npx skills add SammyLin/skills --global                        # 全部，所有專案都能用
npx skills add SammyLin/skills -s store-screenshots --global   # 只裝一個
npx skills add SammyLin/skills -l                              # 列出有哪些
```

也可以當 Claude Code 外掛安裝：`/plugin marketplace add SammyLin/skills`。

## 更新

每台電腦在有新的 push 之後跑：

```bash
npx skills update -g
```

要改 skill 請改這個 repo 的副本，不要改安裝好的那份，下次更新會被覆蓋。

## 新增 skill

1. 建立 `skills/<名稱>/SKILL.md`，frontmatter 要有 `name` 與 `description`，資料夾名稱要等於 `name`。
2. 在這份與 `README.md` 的表格各加一列。
3. 自己寫的 skill：附上 `README.md` 與 `README.zh-TW.md`。
4. 會產出視覺成品的 skill：在 `docs/images/` 放一張範例圖，中英文 README 都要附上（圖放在 `skills/` 之外，安裝時才不會一起裝）。
5. 別人的 skill：授權允許才收，`LICENSE` 放在它的資料夾裡，並註明出處。

## 授權

MIT（見 `LICENSE`）。收錄的 skill 保留各自資料夾裡的授權。
