# Yangzhou-film-skill

## 一水間 · 揚州

一條書縫怎樣變成運河？從門縫、竹節、琴弦到古書版心，鏡頭沿著同一段留白前進。墨線移開，兩側是岸。畫舫過去，尾浪又收回《尚書》的行間。

本倉庫收錄可安裝的 **[$canal-film](skills/canal-film/SKILL.md)**，包括本片定稿的分鏡、B《撥水》與 C《追月》逐音樂譜、Blender 建模與攝影機、GLSL 合成、封裝、校驗和放映頁模板。

| 想做的事 | 閱讀或執行 |
|---|---|
| 看創意如何從審片意見變成鏡頭與音樂 | [導演與聲音手冊](skills/canal-film/references/direction.md) |
| 沒有任何素材，先生成兩版示意片 | [免素材試跑與換片方法](skills/canal-film/references/running.md) |
| 修改漆扇、古琴、畫舫、繡針的三維場景 | [Blender 造物與 4K 製程](skills/canal-film/references/studio.md) |
| 用本機五個檔案拆裝、核驗或重建放映頁 | [五檔還原](skills/canal-film/references/running.md#五檔還原) |
| 查原葉、圖像、音色與擬音 | [素材出處及版本界線](skills/canal-film/references/sources.md) |

### 安裝

下載或複製此私有倉庫後，把整個 `skills/canal-film` 目錄複製到 `$CODEX_HOME/skills/`。沒有設定 `CODEX_HOME` 時使用 `~/.codex/skills/`。保留 `assets`、`references`、`scripts` 和 `agents`。若已存在同名 skill，先比較兩份內容。新會話中可這樣使用。

> 請用 $canal-film，讓我的城市以一條街巷的留白貫穿全片。先做同一畫面兩個配樂的審片，讓每一次場景變化都有形狀或語義上的來由。

### 直接試跑

也可不安裝 skill，在倉庫根目錄用 Python 3.12 和 FFmpeg 試跑。以下命令假設已啟用獨立 Python 環境，並能在 PATH 找到 `ffmpeg` 和 `ffprobe`。

```sh
cd skills/canal-film
python -m pip install -r requirements.txt
python scripts/selftest.py --render
python scripts/preview.py render ../../../canal-review --width 960
```

輸出為 `B.mp4`、`C.mp4` 與 `edit.csv`。兩版共用畫面，使用原先的演奏事件及合成示意音色。中文題字可用 `--font` 指定本機字型。

### 復現界線

定稿為 3840×2160、25 fps、40.80 秒，共 1,020 幀、51 鏡、六章。B 譜 523 筆，C 譜 609 筆。每格對應 1,920 個 48 kHz 立體聲取樣時刻。

- **倉庫本身**可重跑示意片，另裝製作依賴和 Blender 後可生成四種可編輯場景。
- **倉庫加本機定稿**可驗證三支 4K 與兩首純配樂、無損拆裝、重建有 35 則圖錄的放映頁。精確模式會在拆檔時另存封裝資訊，重建後核對五個原檔 SHA-256。
- **逐層重拍**需要 [650 項私有輸入的清單](skills/canal-film/assets/production/inputs.tsv) 中相應的底片、材質、模型、字型與取樣。原工程清理後，成片無法還原所有圖層。

本庫僅保存文字與代碼。原片、參考片、成片、音訊及生成後含圖的放映頁均留在倉庫之外。
