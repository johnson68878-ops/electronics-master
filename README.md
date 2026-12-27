# 基本電學大師通 v1.5

基本電學學習 app（Android WebView 外殼，內容於 `assets/index.html`，單檔離線版）。

- 24 章教學（基本電學 12 章＋電子學 11 章＋實習與儀表，依統測考綱權重）：每章觀念拆解、公式推導、題型地圖、易錯陷阱、統測常考點、例題 20 題、隨堂練習 25 題
- 題庫 2088 題原創單選（依權重配題，含圖形判讀 20 題、跨章綜合 36 題，附分步詳解）
- 固定模擬考 8 回（50 題/100 分鐘，基本側25+電子側25）、隨機模考、章節小考、每日10題、落點診斷、弱點雷達、公式速查、互動實驗、工具箱、錯題本、成績趨勢（localStorage）

- 贊助進階（一年 US$0.99，目前免費預覽、入口低調、不跳收費牆、題庫免費）：錯題本進階分析（章節弱點）、模考成績趨勢、診斷歷史對照、匯出學習紀錄（JSON/CSV/文字摘要）

- Package: `com.huang.electronics`
- versionCode 6 / versionName 1.5
- minSdk 26 / targetSdk 36

Android WebView app 原始碼（assets/index.html + Java 外殼）。簽章金鑰與密碼不入庫，建置時以環境變數 `KEYSTORE_PASSWORD` 提供，金鑰檔置於 `~/.android-keys/electronics-release.keystore`（alias `electronics`）。

## 版權聲明

Copyright © 2026 黃仲凱. All rights reserved. 保留所有權利。

未經著作權人事先書面許可，不得複製、修改、散布或商用本專案的程式碼、題庫內容、文字與圖片。詳見 [LICENSE](LICENSE)。

v1.5（versionCode 6）：贊助推薦加強——贊助頁加免費 vs 進階對照表（題庫免費）、一年 US$0.99 最划算（約 NT$32／年、每天約 NT$0.09、每天不到 NT$1）、同類對照（ElectronEdu PRO 月 NT$199／年 NT$1,490、大考刷刷月 NT$199／年 NT$999，2026-12 查證）、正式版首月試用優惠規劃標示；開 app 不跳收費牆，點錯題弱點／模考趨勢／診斷歷史／匯出等進階入口才出現一次推薦彈窗，可關閉或先免費預覽繼續，不重複跳、不鎖死。正式版走 Play 訂閱，尚未接 Billing。

## 原始碼與還原編譯（Codex）

- `app.py`：Python 原始碼（標準函式庫），`python3 app.py` 本機預覽與 APK 相同介面（http://127.0.0.1:8773/）。
- `build.py`：可攜式編譯腳本，`python3 build.py` 從倉庫根目錄編出 APK（簽章走環境變數 KEYSTORE/KEYSTORE_PASSWORD，金鑰密碼不入庫）。
- `架構說明.md`：完整架構、檔案清單與還原步驟。
- `assets/index.html`：介面原始碼（WebView 載入同一份），`src/`：Android 外殼，`AndroidManifest.xml`/`res/`：清單與資源。

圖示以 res-base64/*.b64 入庫、build.py 編譯前自動還原。GitHub 遠端倉庫尚未建立（待使用者建空倉庫授權），本 staging 已齊全可直接推送。
