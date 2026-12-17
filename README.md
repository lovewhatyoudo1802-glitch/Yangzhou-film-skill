# 從題材到鏡頭

**一套從構思、試剪到審片的短片創作方法。** 以揚州《一水間》為例，保留創意怎樣形成、哪一步曾經走過頭、看過之後為甚麼改，以及下一部作品可以怎樣重新判斷。

一個反字刻在木頭上，觀眾會等它正過來。印出「州」，字義裡有了水。船從書裡開出去，尾浪收回紙上，這才讀到「淮海惟揚州」。

這幾秒裡曾經想多放一本書。後來刪去一部很有分量的著作，才讓第一個字有時間變成一條河。換一個題材，也可以問同一個問題。**哪一鏡已經向觀眾許諾了下一件事，卻遲遲沒讓它發生？**

## 開始自己的作品

| 目前在做甚麼 | 從哪裡開始 |
|---|---|
| 喜歡一支參考片，還沒有自己的構思 | [創作方法與 skill 入口](skills/canal-film/SKILL.md) |
| 想知道創意怎樣經過一輪輪試錯才成立 | [《一水間》的九段取捨](skills/canal-film/references/decisions.md) |
| 有了素材，想試不同的剪法 | [同一批蘇州素材、修一盞燈、用聲音拍回家](skills/canal-film/references/workshop.md) |
| 粗剪讓人覺得假、慢、重音沒力、收得太急 | [從感受到對照試驗](skills/canal-film/references/review.md) |
| 準備記錄自己的取捨 | [可複製的創作底稿](skills/canal-film/references/worksheet.md) |

只看方法可以直接讀。想在 Codex 裡使用，或用自己的素材估算時長，再往下走。

## 安裝

下載或複製此私有倉庫後，把整個 `skills/canal-film` 目錄複製到 `$CODEX_HOME/skills/`。沒有設定 `CODEX_HOME` 時使用 `~/.codex/skills/`。保留 `assets`、`references`、`scripts` 和 `agents`。若已存在同名 skill，先比較兩份內容。新會話中可這樣使用。

> 請用 $canal-film，幫我把一間即將打烊的店拍成短片。我想讓人感覺它開了很久，手裡只有今天的影像。試兩個不同的方向，選一個寫出最難成立的那幾秒，說明怎樣判斷有沒有效。

> 請用 $canal-film 看這段粗剪。最後已經很美，但我在倒數六秒時就以為它要結束了。先保住我喜歡的地方，找出這個感覺從哪裡來，再決定該短收還是繼續。

## 在自己的電腦試剪

以下從倉庫根目錄開始。使用獨立的 Python 3.12 環境及 PATH 中的 FFmpeg、ffprobe。[完整用法與錯誤排查](skills/canal-film/references/running.md)含 Windows、macOS 和 Linux 的命令。

```sh
cd skills/canal-film
python -m pip install -r requirements.txt
python scripts/preview.py init ../../../my-film --blank
python scripts/preview.py render ../../../first-cut --project ../../../my-film --width 960
```

新專案帶一份創作底稿和三張可增刪的分鏡卡。先用 `silent.mp4` 看時間，再換成自己的圖像與聲音。指定 `--font` 加本機中文字型即可顯示中文卡面。試剪卡只用來判斷長短。

## 揚州《一水間》案例庫

| 想再深入一步 | 查閱或執行 |
|---|---|
| 逐格對照六章、鏡內動作、聲音、邊款與圖錄 | [定稿對照](skills/canal-film/references/direction.md) |
| 聽 B《撥水》和 C《追月》在同一畫面上的差別 | 在 skill 目錄執行 `python scripts/preview.py render ../../../canal-review --width 960`。輸出 `B.mp4`、`C.mp4` 及 `edit.csv`，使用程式繪圖及合成示意音色 |
| 實測新作和案例的試剪流程 | `python scripts/selftest.py --render` |
| 研究漆扇、古琴、畫舫、繡針、攝影機與合成 | [Blender 造物與 4K 製程](skills/canal-film/references/studio.md) |
| 核驗、拆裝定稿或重建放映頁 | [五檔還原](skills/canal-film/references/running.md#五檔還原) |
| 查原葉、圖像、音色與擬音 | [素材出處及版本界線](skills/canal-film/references/sources.md) |

### 復現界線

定稿為 3840×2160、25 fps、40.80 秒，共 1,020 幀、51 鏡、六章。B 譜 523 筆，C 譜 609 筆。每格對應 1,920 個 48 kHz 立體聲取樣時刻。

- **倉庫本身**可重跑示意片，另裝製作依賴和 Blender 後可生成四種可編輯場景。
- **倉庫加本機定稿**可驗證三支 4K 與兩首純配樂、無損拆裝、重建有 35 則圖錄的放映頁。精確模式會在拆檔時另存封裝資訊，重建後核對五個原檔 SHA-256。
- **逐層重拍**需要 [650 項私有輸入的清單](skills/canal-film/assets/production/inputs.tsv) 中相應的底片、材質、模型、字型與取樣。原工程清理後，成片無法還原所有圖層。

本庫僅保存文字與代碼。原片、參考片、成片、音訊及生成後含圖的放映頁均留在倉庫之外。
