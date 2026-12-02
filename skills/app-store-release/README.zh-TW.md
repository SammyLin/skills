# app-store-release

[English](README.md) · 繁體中文

iOS App 的統一發版流程，跑在 GitHub Actions 和自架的 Mac 上：**合併進 `main` 就發 TestFlight 測試版；在那個提交打 `vX.Y` 標籤就送 App Store 審查。**

建置號是「基數＋提交數」，同一個提交永遠算出同一個號碼，送審時光看標籤就找得到要掛哪個建置。商店文字（名稱、副標題、關鍵字、描述、新功能說明）放在 repo 裡，一個語言一個 JSON 檔，透過 App Store Connect API 寫進去。寫入任何東西之前，送審前檢查會擋下：標籤跟版本號不同或不在主線上、這個提交沒發過測試版、新功能說明沒寫或跟上架版一樣、文字超過蘋果的字數限制。每支腳本都有只讀模式，只印出會改什麼，所以整個送審可以先試跑，版本在審核中也能試。

`templates/` 裡有 API 小工具、送審和檢查腳本、商店文字檢查、已上架 App 用的一次性匯出腳本，以及兩個 workflow。

在 Claude Code 用 `/app-store-release`，或說「設定發版流程」「合併就發測試版、打標籤送審」「為什麼送審掛錯建置」。

MIT 授權。
