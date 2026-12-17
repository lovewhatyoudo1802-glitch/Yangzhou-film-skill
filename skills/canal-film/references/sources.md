# 素材出處與版本界線

以下索引整理自製作時保留的片記和定稿圖錄。連結供尋訪來源及日後核對，不會在執行時下載。公開可見的館藏圖、影像、字型及取樣各有自己的使用條件。將新片用於公開展示時，逐項記錄所採的檔案版本、作者、用途、修改及授權。

## 文字與原葉

| 片中的線索 | 來源與查找方式 |
|---|---|
| 首尾兩句 | 王安石[〈泊船瓜洲〉](https://zh.wikisource.org/zh-hant/泊船瓜洲)。片首讀「京口瓜洲一水間」，片尾接「明月何時照我還」 |
| 版心與魚尾 | [臺大圖書館版刻行款圖例](https://www.lib.ntu.edu.tw/events/eastasia/page_010.htm)。片中將對摺標記移到書縫，屬於構圖化用 |
| 「水中可居者曰州」 | 日本國立公文書館[《說文解字》相關著錄](https://www.digital.archives.go.jp/item/4041523)與[第十二冊](https://www.digital.archives.go.jp/file/1071762)，館藏 278-0051，原製作索引圖 110 |
| 揚州學派 | [《王刊四種》](https://www.digital.archives.go.jp/item/590295)，館藏 371-0064。早稿用王引之《經義述聞》題葉。定稿刪去相鄰的第二次翻書 |
| 「淮海惟揚州」「厥包橘柚」 | [《書集傳纂疏》](https://www.digital.archives.go.jp/item/3970154)，館藏 273-0132，第二冊圖 8–10。參照[《尚書》〈禹貢〉](https://zh.wikisource.org/zh-hant/尚書/禹貢)。古九州範圍與今市域有別 |
| 鹹鴨蛋與橘子 | 汪曾祺〈端午的鴨蛋〉及[相關讀記](https://www.chinawriter.com.cn/n1/2017/1214/c404014-29706815.html)，朱自清[〈背影〉](https://zh.wikisource.org/zh-hant/背影)。車窗由文字轉譯，送別發生在浦口 |

## 影像與工藝

- 原片採用過中國日報網揚州旅遊專頁的[高郵](https://subsites.chinadaily.com.cn/yangzhoutravel/2024-07/07/c_1002677.htm)、[雕版](https://subsites.chinadaily.com.cn/yangzhoutravel/2023-07/07/c_901170.htm)、[運河博物館](https://subsites.chinadaily.com.cn/yangzhoutravel/2024-06/26/c_999297.htm)等來源，經過取景、調速、分色和合成。
- [鑒真大道櫻花](https://m.jstv.com/photo/2024/3/28/1222550496080650240.html)、[三灣漆扇](https://tour.jschina.com.cn/gdxw/202405/t20240527_3411657.shtml)、[揚州剪紙](https://www.ihchina.cn/project_details/20045/)、[剪影橋設計](https://jsnews.jschina.com.cn/yz/a/201704/t20170424_405027.shtml)、[三灣攝影](https://m.cnhubei.com/content/2021-04/26/content_13758735.html)。片中的船、尾波、穿針、扇、燈與紙橋含數位製作，茶點、刺繡和車窗含生成素材。
- [正風毛筆字體](https://github.com/max32002/MasaFont)及本機書法字型用於題字與邊款。實際用過的兩個字型檔名與校驗值在 `assets/production/inputs.tsv`。倉庫不分發字型和嵌入字型的舊網頁。

## 樂譜、音色與擬音

保留 B《撥水》、C《追月》的逐音事件和配器演算法。原聲是分離的兩份純音樂母帶。正片音軌還包含環境和動作聲。勿用抽取正片音軌的方式替代純音樂。

- 古琴單音取樣記錄為 RafaelCaro，[Guqin-open-strings.wav](https://freesound.org/people/RafaelCaro/sounds/176266/)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。製作中做過分音、變調、止音、按滑、濾波及空間處理。
- 長笛與弦樂的製作記錄包含 Versilian Studios [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 及[音源目錄](https://github.com/sgossner/VSCO-2-CE)。另有單音表和合成音色。個別單音若缺乏可核對的再分發條件，改用自有錄音或程式音源。
- 動作聲來源記錄包括 Erbsland-Music 的[倒茶](https://freesound.org/s/634133/)、Ashe Kirk／OwlStorm 的[翻頁](https://freesound.org/s/320148/)及 SoundsLikeYukon 的[岸邊水聲](https://freesound.org/s/758708/)。片中另有合成的車輪、破殼與剪刀聲。定稿擬音的截取、進出和幅度可查 `player16.py` 的 `foley()`。

## 可帶到新專案的東西

保留「形狀、動作、故事」三者相接的方法，以及同一畫面搭配兩種音樂的審片方式。過往參考影片只用來研究視覺連續性與疏密拍點。這裡沒有它的畫格、音軌或下載器。舊稿《照我還》的時碼與樂譜也不作為 40.80 秒定稿依據。
