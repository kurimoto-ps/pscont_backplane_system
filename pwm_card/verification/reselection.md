# PWM6 Rev. 0.4 部品選定　2026-12-12 JST

[両社本番API照会](inventory_rev04.csv)は変更前の3品と採用29品。DigiKeyは日本向け直販の最小注文数1の梱包を選び、同一在庫を共有する別梱包や第三者在庫は加算しない。総数が省略された品目は各梱包の明示的なゼロを確認。Nexperia 2品はキーワード検索の完全一致。F1は製品詳細404、検索でも一致なしのため空欄。Mouserは日本向け、注文単位・最小数とも1。入荷予定は除外。照会時点の数量で発注、確保はしていない。

|対象|変更前（両社0）|採用|12枚必要数|Mouser|DigiKey|
|---|---|---|---:|---:|---:|
|U3|STM32G474RET6|STM32G474VBT6|12|228|0|
|U21|SN74LVC1G123DCUR|SN74LVC1G123DCTT|12|13825|5039|
|U11～16、U20|SN74LVC1G74DCUR|SN74LVC1G74DCUT|84|1591|8356|

HRTIM A/B/Cの各2出力、REFCLK、SYNC、SPI1と既存のGPIO割当を維持するため同系列を選択。128 KBに収まるかはリンク後の確認が必要。64ピンの[STM32F334R8T6](https://www.st.com/resource/en/datasheet/stm32f334r8.pdf)はMouser 514、DigiKey 578。Flash 64 KB、HRTIM1_SCINはPB2で現割当のRUNと競合するため、移行には端子再配置とタイマ再計算が必要。DS9994 Rev 9の機能概要・ポートBの代替機能表を参照。高速異常停止は引き続き外部ハード回路で行う。

## 端子と実装候補

|対象|メーカー指定|配布データ|今回の実データ|差|影響|
|---|---|---|---|---|---|
|U3|[ST DS12288 Rev 6](https://www.st.com/resource/en/datasheet/stm32g474cb.pdf) 図9、72、発注記号|KiCad LQFP100 長1.6|ST_LQFP100 1.20×0.30、列間15.50、ピッチ0.50|長さ−0.40|14 mm角、全端子再割当|
|U21|[TI SCES586E](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) 図4-1、表4-1、DCT0008A|SSOP-8 2.95×2.8のランド1.60×0.30、列間3.40|TI_DCT0008A 1.10×0.40、列間3.80、ピッチ0.65|DCUからDCTへ|信号順は同一。ランド変更|
|U11～16、U20|[TI SCES794G](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) 図5-1、DCU0008A|VSSOP-8 1.25×0.35、列間2.80|TI_DCU0008A 0.85×0.30、列間3.10、ピッチ0.50|同じDCU、小巻に変更|推奨ランド採用|

寸法はmm、部品面上面視で左上1番から反時計回り。検査対象は回路シンボルとプロジェクト内の候補フットプリント。PCB未作成。シルク・マスクの製造余裕、ステンシル、配置と実装向き、実機のPWM・停止遅延は未検証。

Rev. 0.3 XML（SHA-256 974d03f978bf15c63b117fbc6a1751d4e22f8bdc51b263f41de794f7e807c48d）と比較。U3は同一機能に端子番号を換算し、BOOT0の自動ネット名のU3→U3Aを正規化。旧953端子で接続先の差なし。追加はU3の64番VDD、63番VSS、C68（100 nF）の両端、未使用34端子。C68は64番直近に配置する。

資料SHA-256（上記の順）
- DS12288 `b018e20dbe34b63a43e49365518b186ef0e0e8e899deeabc1c9f53a3a10c1add`
- SCES586E `7248ef0ff62af4d2da172bb2900f0f1f136a6ae90109a6485228e01269fa1c1d`
- SCES794G `e46a5a867fec742290000dca5ed3b291535f3c4418ef2ae267acc4ab51b26d8a`
- DS9994 `4727fd8b6c87c9e0780998ac347f98900e6f1573e534780b405584b38acafbf9`
