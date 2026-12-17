# 執行與故障排查

命令在含 `SKILL.md` 的目錄執行。請把範例中的工作路徑換成自己的空目錄名稱，原片和生產物留在 skill 之外。程式自行建立新目錄，已有同名結果時換一個名稱。

## 最小環境

使用 Python 3.12 和含 `ffmpeg`、`ffprobe` 的 PATH。五檔核驗、拆裝、放映頁只用 Python 標準函式庫和 FFmpeg。示意片另用 NumPy、Pillow、libx264 和 AAC。放映頁要有 MJPEG、libwebp 編碼器。本案實測 FFmpeg n9.1-10-g918444b930。

在獨立環境安裝，避免改動其他工程。以下為 Windows PowerShell。

```powershell
py -3.12 -m venv ../canal-env
$py = (Resolve-Path '../canal-env/Scripts/python.exe').Path
& $py -m pip install -r requirements.txt
& $py scripts/preview.py render ../review
```

macOS 或 Linux 可執行下列命令。其他章節的 `python` 均指這個環境的直譯器。

```sh
python3.12 -m venv ../canal-env
. ../canal-env/bin/activate
python -m pip install -r requirements.txt
python scripts/preview.py render ../review
```

若只有 `uv`，可用 `uv run --no-project --python 3.12 --with-requirements requirements.txt scripts/preview.py render ../review`。需要節拍分析、造物或完整製程時改用 `requirements-studio.txt`。本次實機驗證為 Windows，其他系統的字型、OpenGL 和 Cycles 後端需另測。

可先執行 `python scripts/selftest.py` 檢查時間表和素材清單。加上 `--render` 可實際跑雙配樂示意片、無聲分鏡卡和單軌試剪，並測試換片、時間錯位與素材不足。若 FFmpeg 無法寫入系統暫存區，加上 `--scratch` 並指定既有的可寫目錄。

## 從空白開始

只有構思或審片時，直接用[創作底稿](worksheet.md)即可。以下命令從一個全新的題材試長短。先完成上面的環境安裝。第二次輸出請換一個新路徑。

```sh
python scripts/preview.py init ../my-film --blank
python scripts/preview.py check ../my-film
python scripts/preview.py render ../first-cut --project ../my-film --width 960
```

取得 `worksheet.md`、`timeline.json` 和空的 `media/`。不帶入揚州的畫面、詩、樂譜或地名。初始三張卡共六秒，分別為 50、30、70 格，方便試[修燈練習](workshop.md)。可以增刪、換序、重定長度。上方數字是首格、下一鏡首格和本鏡格數，底線表示這一鏡已用去的時間。

- **先寫動作。** 把 `label` 改成短句。指定 `--font` 和本機支援相應文字的字型才會顯示中文。無字型時，非 ASCII 標籤會以 `id` 代替。想分行可在 JSON 字串裡寫 `\n`。請將時間表存成 UTF-8。
- **換入素材。** 把檔案放進 `media/`。刪去對應鏡頭的 `"card": true`，換成 `"file": "media/hand.mp4"` 等欄位。未拍的鏡頭可繼續用卡。影片只取畫面。圖片的焦點、縮放與片段入點見下節。
- **自己定時。** 修改 `fps`、`frames` 和每鏡的 `start`、`end`。首鏡從 0 開始，尾端不含在內。相鄰兩鏡連續，最後的 `end` 等於 `frames`。`internal` 可記鏡內落點，程式檢查格數，不會替素材自動做動作或加聲音。
- **選擇聲音。** `"audio": null` 給出沒有音軌的 `silent.mp4`。把這一行改成 `"audio": "media/room.wav"`，就會用一份完整的自備聲軌輸出 `mix.mp4`。也可提供下節的 B、C 兩個檔案。各模式均寫 `edit.csv`。保留 `audio` 欄位，刪除整個欄位會改走讀取兩份樂譜的舊流程。

例如把六秒版的第一鏡換成一段手部影片，中間用字卡試時間，末鏡給一張已拍的書頁。以下需要準備兩份同名素材，執行時替換整份 `timeline.json`。

```json
{
  "fps": 25,
  "sample_rate": 48000,
  "frames": 150,
  "audio": null,
  "shots": [
    {"id":"off","start":0,"end":50,"file":"media/hand.mp4","in_seconds":0.2},
    {"id":"release","start":50,"end":80,"card":true,"label":"再度鬆手"},
    {"id":"read","start":80,"end":150,"file":"media/book.jpg","zoom":[1,1]}
  ]
}
```

卡片和照片適合先定時間。要判斷鬆手後的等待或翻頁的重量，最後仍須換入真能看見動作的素材。比較聲音時，鎖住這份畫面，只改 `audio`，渲染到另一個輸出目錄。單條或雙條自備聲軌都需是純音訊，解碼成 48 kHz 後每聲道剛好 `frames × 48000 ÷ fps` 個取樣，這裡為 288,000。不自動循環、補靜音或截掉尾音。

## 試跑《一水間》

```sh
python scripts/preview.py render ../review-01 --width 960
python scripts/preview.py render ../review-02 --font "../fonts/書法.ttf" --music "../成片_4K"
```

預設輸出 `B.mp4`、`C.mp4`、`edit.csv`。兩個 MP4 共用 H.264 畫面。第一條命令讀取本案樂譜，以程式繪圖和合成音色檢查動作、留白和節拍。第二條讀取本機的字型與兩首純配樂，沒有擬音。未供字型時只畫節奏標記與羅馬字標籤。審片可選 320 至 3840 之間可被 32 整除的寬度，預設 640，比例 16∶9。程式繪製的分鏡不可當作實景或原片重製。

## 從揚州定稿改編

只有打算沿用本片節奏時才用以下不帶 `--blank` 的初始化。它會複製 51 鏡和 B、C 樂譜。

```sh
python scripts/preview.py init ../river
python scripts/preview.py check ../river
python scripts/preview.py render ../river-review --project ../river --width 1280
```

在 `../river` 改寫 `timeline.json` 和兩份 CSV。相對檔名以該目錄為根。範例保留原時長，可以先試著把「門」換成自己的巷子，把「天」換成街巷中的動作。以下兩列替換原先相同區間的列。

```json
[
  {"id":"alley","label":"巷口","start":72,"end":100,"file":"media/alley.jpg","focus":[0.48,0.58],"zoom":[1.0,1.09]},
  {"id":"eaves","label":"滴水","start":100,"end":114,"file":"media/drop.mp4","in_seconds":1.2}
]
```

- 每鏡的 `start` 包含首格，`end` 不含末端。從零連續，最後的 `end` 需等於 `frames`。每鏡有唯一 ASCII 代號。靜圖支援 PNG、JPEG、WebP，依 `focus` 與兩端的 `zoom` 取景。影片支援 MP4、MOV、MKV，從 `in_seconds` 起算，按輸出幀率置中裁切，只取畫面。素材太短會中止。
- 沒有 `file` 的鏡頭用同名示意畫。也可指定 `"art":"rail"` 等已存在的代號。這些動作按原鏡相位重定時。片頭、片尾等示意畫在 `scripts/motif.py` 內含本片專用文字，單改 `label` 無法全部替換。新作品請改用自己的畫面或分鏡卡。圖錄、邊款與章名是原案的編輯資料，審片程式不會自動把所有文字壓入畫面。
- `poem` 記七字節點，`internal` 記重要鏡內動作。重新編曲時讓音符對準這些節點。改變整體片長時同步重寫 `frames`、`chapters`、`poem`、`internal`、地方圖錄與音樂，移除不再需要的條目。時基可用能整除 48,000 的正整數 fps，原案為 25。
- 每份 CSV 以 `on_frame` 表示預定拍點，`start` 是含演奏修正的入音格，可為小數。`duration_f` 以格計，`note` 用 MIDI 音號，`touch` 保留演奏權重，`slide` 以半音計。原取樣的起音提前量 `pickup_sec` 已反映於演奏資料，示意音源不再扣一次。支援音色見 `scripts/timbres.py` 的 `VOICES`。
- 若有自己的配樂，可在 JSON 根層增加 `"audio":{"B":"media/first.wav","C":"media/second.flac"}`，兩曲轉成 48 kHz 後都必須與畫面等長。命令列的 `--music` 會優先套用本片原聲。用有擬音的音軌時請在交付說明中標示。
- `check` 先看鏡頭與路徑是否成立。正式解碼、音符內容、時長和雙版本差異在 `render` 時驗證。若遇到中途錯誤，保留報錯處，修正後另開新的輸出目錄。

## 五檔還原

只適用於《一水間》40.80 秒定稿。目錄結構如下，供應的是成片與純配樂，無需試剪片或參考片。

```text
成片_4K/
  一水間_揚州_B_撥水_4K.mp4
  一水間_揚州_C_追月_4K.mp4
  一水間_揚州_雙音軌_4K.mkv
  原聲/
    B_撥水_純配樂.flac
    C_追月_純配樂.flac
```

```sh
python scripts/release.py audit "../成片_4K" --strict
python scripts/release.py split "../成片_4K" ../private-parts --exact
python scripts/release.py pack ../private-parts ../restored --exact
python scripts/screen.py ../restored ../restored/00_一水間.html
```

`split` 產生一條共用 AVC、兩條 AAC、一條 HEVC、兩條含擬音 FLAC、兩份純配樂與清單。首次拆裝另留約 3.5 GiB 工作空間。`--exact` 在本機保存封裝欄位和交錯順序，重封時逐包驗證實際內容，然後比對五個原檔的整檔 SHA-256。這套索引只適用於本片的 MP4 和音訊未使用 Matroska lacing 的 MKV。若其他版本 FFprobe 無法定位封包，會停止精確模式。

兩步都省略 `--exact` 則由 FFmpeg 無損重封，保留聲畫內容和章節，容器的識別碼或位元率欄位可能不同。這時用 `audit --match` 檢查畫面、AAC 以及解碼後的 24 位元樣本。單用 `audit` 只檢查本案規格與各版本間的關係。`--fast` 略過完整影片解碼。已壞掉或遺失的封包不能靠雜湊補回。

`screen.py` 從 B 版擷取封面與圖錄，HTML 使用相對路徑。可選 `--font 字型.woff` 嵌入一份准許嵌入的本機字型。未提供就採系統字型。縮圖從交付片重取，和早先從合成底片截取的版本會有細微差異。重新生成後的 HTML、音軌、封裝索引與拆檔資料皆為私有內容。

## 檢查聲畫

```sh
python -m pip install -r requirements-studio.txt
python scripts/beats.py "../成片_4K" --report ../attacks.csv
```

`beats.py` 使用原案固定時碼檢查 50 個換鏡、詩句和鏡內節點，記下聽覺起點相對預定格的毫秒差。負值為提前。輸出另含音頭強度、前後能量、縮圖幀差。預設對換鏡套用 ±20 毫秒人工複看門檻，最後半秒低於 −50 dBFS 也會標記。在不同節拍的新片上，先重寫事件表再量度。

## 先排查這些問題

| 現象 | 處理方式 |
|---|---|
| FFmpeg 報 Permission denied 或 Broken pipe | 先讀編碼器最早的錯誤。若它無法建立檔案，改用可寫的新輸出路徑。自測可另給 `--scratch` 指向已有的可寫目錄 |
| 找不到 FFmpeg | 將可執行檔所在的 bin 目錄加入當前工作階段 PATH，並檢查 `ffmpeg -encoders` |
| 中文方框或印章不對 | 供應涵蓋正體、異體字的本機字型。查看字形實際邊框與重心 |
| 兩版切換像跳了一拍 | 比視訊封包、首個 PTS、AAC 預捲及實際取樣數。使用同一條無聲畫面封裝 |
| 音樂在結尾像被砍斷 | 查看最後一個演奏事件、最後半秒能量與聲道相位。避免用追加靜音或凍幀補時 |
| 原始工程報缺圖層 | 先讀 [原製作工程](studio.md) 的素材分組。手上只有五檔時走本頁的拆裝或審片流程 |
