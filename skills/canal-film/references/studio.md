# 原製作工程

## 可從空目錄生成的 Blender 物件

在 Python 3.12 環境中安裝 `requirements-studio.txt`。本案使用 Blender 5.3.0、Cycles、OpenGL 4.3、RTX 5070。Blender 執行本身的 Python，不要用系統 Python 安裝 `bpy`。命令內的 `blender` 可改為可執行檔的完整路徑。各次使用不同工作目錄。

```sh
python scripts/craft.py ../craft fan qin boat needle --blender blender --width 960 --samples 16
python scripts/craft.py ../fan-shot fan --mode sequence --width 1920 --samples 64
```

`--mode scene` 只建場景，`still` 加一張檢視圖，`sequence` 輸出原模型動畫區間。可編輯檔在 `工作目錄/一水間/volume`，圖在 `工作目錄/一水間/cache/物件代號`。沒有 OptiX 時自動嘗試 CPU。可用環境變數 `CANAL_CYCLES=CPU` 指定。漆面圖仍需要可用的 OpenGL 4.3 context。

| 代號 | 物件與原始畫格 | 可重用的做法 |
|---|---|---|
| fan | 漆扇迴瀾，555–592 | `ebru.py` 用種子 18 生成漆層和金屬遮罩，`drifting.py` 計算水面，`turnpath.py` 控制手柄轉動，`swept.py` 建扇、漆珠和水滴 |
| qin | 七弦，64–95 | 以低角度高光隔開琴面與琴弦 |
| boat | 畫舫，248–331 | 船體單獨渲染成 1∶3 的透明底片，留給河面合成使用 |
| needle | 穿針引線，560–583 | `forge.py` 生成連續針眼和針身，三股捻線沿空間曲線行進 |

模型動畫格號與最終剪接格號不同。漆扇的 555–592 是可編輯原始動作，成片只保留 600–626 一次轉身。最後的攝影機與取時參看 `edit/closeb.py`、`edit/lens3.py`。無「陵廣」印文字型時，漆扇腳本改畫雙水道。要提供原印，可在 `CANAL_FONTS` 指向的目錄放入有權使用的 `seal.ttf`。這幾種生成物不需要原影片。

## 有私有素材時才使用的工程

程式位於 [production](../assets/production)，[inputs.tsv](../assets/production/inputs.tsv) 記錄實際讀取的相對路徑、檔案大小和 SHA-256。清單無法解出素材，亦無法從成片取得被遮住的紋理、深度、字型或完整樂器單音。初次使用可先做 `init` 和 `check`，缺件時回到 [免素材審片或五檔還原](running.md)。

| 分組 | 數量 | 用途 |
|---|---:|---|
| picture | 450 | 來源底片、圖層、深度、標題、古籍圖與兩份字型 |
| plates | 128 | 完成的 3840×2160 16 位元 PNG，供 4K 合成直接讀取 |
| models | 7 | 五個場景與兩份燈景用圖，供重算上述 128 幀 |
| sound | 65 | 單音、音色資料和既有的環境、擬音兩條素材 |

```sh
python scripts/production.py init ../studio
python scripts/production.py check ../studio --groups sound picture plates --strict
```

在兩個命令之間，依 TSV 將私有資料放在 `../studio` 下。不要再套一層資料夾。只有代碼的工作目錄會列出缺件並中止。來源必須可信，尤其是 Blender、字型與音色資料。若剛好有原模型但沒有渲染幀，改用下列命令。已存在且通過檔頭檢查的幀會跳過。

```sh
python scripts/production.py check ../studio --groups models --strict
python scripts/production.py negatives ../studio --blender blender
```

`--jobs fan` 可只重算一組。其他組是 needle、lantern、cut、qiong、paper。四個通用物件之外的建模原碼也保留在 `models/`。其中 `paper.py`、`snips.py`、`florets.py`、`folio.py`、`xylograph.py` 分別需要窗花遮罩、紅紙表面、花形輪廓、掃描頁、雕版高度資料。這些較早的設計檔不屬於上述 650 項製作輸入。它們不能單靠清單從零生成。`twinrule.py` 在已建成的翻頁場景中對指定紙面施加版心材質。

## 按製程執行

1. `python scripts/production.py score ../studio`。讀取 `silk16.py`、`chase16.py` 的旋律資料，經 `playb.py`、`relief3.py` 修正演奏。寫出音樂總線、混音、事件和分軌。只想重做聲音，供應 sound 組即可。
2. `python scripts/production.py render ../studio`。按 0、181、324、504、600、684、764、930、1020 分八卷。攝影機按需要做時間取樣，字幕在最終解析度疊印。每卷寫成 12 位元平面 RGB FFV1，保留 slice CRC。全套底片約需 18 GiB，建議在輸入素材之外再預留 35 GiB。
3. `python scripts/production.py encode ../studio`。經 zscale 轉換 Rec.709、有限範圍與誤差擴散抖動。AVC 使用 x264 High 5.1，Archive 使用 x265 Main 10 High Tier 5.2，限制量化以保護快速換鏡第一格。需要 FFmpeg 的 `zscale`、`libx264`、`libx265`、`ffv1`、`flac`、`aac`。
4. `python scripts/production.py compare ../studio`。兩種輸出各與相同位深和色度網格的底片逐幀比較 SSIM。以上三步可用 `--reels 0 1` 單獨試卷。輸出會跳過已完成分卷。若修改代碼或輸入，另建工作目錄，以免沿用舊卷。
5. `python scripts/production.py package ../studio`。直接從兩份混音生成 320 kb/s AAC，不依賴審片視頻。兩份 MP4 共用同一條畫面。雙音軌 MKV 保存兩條 24 位元 FLAC，每包 1,920 個取樣時刻。六個分章從整格開始。獨立純配樂在加擬音之前分出，使用同一套動態平衡和固定種子的抖動。
6. `python scripts/production.py verify ../studio`。比較六個章節起點的畫格與兩軌樣本，逐支解碼，查時間和換鏡起音。新片在 `../studio/一水間/cache/edition16/成片_4K`。放映頁另用 `screen.py` 產生。

`python scripts/production.py all ../studio` 串行執行上述六步，要求已有 128 張底片。只有原始檔案才使用 `--strict` 檢查輸入。跨硬體重渲染的像素、編碼器的多執行緒位元分配或容器識別碼都可能不同。每一次重新合成的結果都要另存。

## 這次驗證了甚麼

打包 skill 時曾用完整的私有輸入重做配樂、八卷合成、兩種編碼與封裝。重建的 1,020 格逐格對照數據和 99 份縮圖對上原紀錄，兩曲的 AAC、混音 PCM 和純配樂檔案雜湊也一致。重新壓縮的平均 SSIM 約為 AVC 0.98805、Archive 0.99401。這輪合成沿用已有的 128 張 4K 底片。另從空目錄建立並渲染了四個獨立模型的檢視圖。

若目標是逐位元保留本案定稿，使用 `release.py split --exact` 與 `pack --exact`。壓縮量測只描述重編碼的保真度，不能證明鏡頭符合審美。
