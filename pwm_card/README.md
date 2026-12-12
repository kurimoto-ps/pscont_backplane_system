# 6 CH PWMカード　Rev. 0.5

**[設計根拠とセルフレビュー PDF](PWM6_design_review.pdf)**　1～12ページは回路図と同じ番号。13ページは停止時間と試験計画、14ページはメーカー資料。

試作前の回路案。5 V低下・復帰時の誤発光防止、4 W枠と上流保護、A/B間のハード停止、光路の余裕は未解決。実ゲート接続・製造は未承認。

[KiCad 10](pwm6.kicad_pro) · [回路図 PDF](pwm6.pdf) · [部品表](BOM.csv) · [マイコン選定](verification/mcu_selection.md) · [両社在庫](verification/inventory_rev05.csv) · [検証範囲](verification/review.md) · [作業メモ](work_notes/README.md)

STM32G474VBT6（LQFP100、Flash 128 KB）のHRTIMで6本のゲート指令を生成する。試験は模擬負荷で行う。J1の12 VをF1経由で受け、U1が3.3 Vのロジック、U2が5 Vの光入出力を給電する。

| 動作 | CH1 | CH2 | CH3 | CH4 | CH5 | CH6 |
|---|---|---|---|---|---|---|
| 三相 | U上 | U下 | V上 | V下 | W上 | W下 |
| 2象限チョッパ3パラ | S1 | S4 | S1 | S4 | S1 | S4 |

三相は3組の相補PWMで、デッドタイム設定は0～20 µs、100 ns刻み。チョッパは同一dutyでキャリアを180°ずらす。S2とS3はダイオード。周波数は1～2 kHz。REFCLKを基準とし、SYNCで位相を合わせる。SPI1で運転中はduty指令、停止中は設定と異常CH情報を扱う。設定範囲は実機での許容範囲を保証しない。

## 接続

| 接続 | 役割 |
|---|---|
| J1 | [試験アダプタ](../test_adapters/jparc_bench_adapter/README.md)のJ2と嵌合。[48極対応](verification/J1_J2.csv) |
| J2 | STLINK-V3SET用STDC14。付属のSTDC14両端ケーブルを使用。3番は電圧検出、給電はJ1。囲いなしのため1番を照合 |
| J3 | 電源を切って選択。1–2は光応答、2–3はHILS応答。未装着時は禁止 |
| J4 | 非絶縁HILS。1～20番はPWM1～6、SYNC、RUN。21～40番は応答1～6、READY、予備。9/10、19/20、29/30、39/40はGND。各信号は奇数P、偶数N。受信端100 Ω、同一ラック内1～3 mを想定 |
| J5 | 1～5番は予備入力の受信出力、GND、SYNC、RUN、GND |

光応答は正常時連続受光。選択中の応答が異常になると各CHのラッチを非同期クリアし、FLT1～6で原因を保持する。SLOT_OK_Nでマスタに通知し、PERMIT_Nの解除でも出力を禁止する。全12枚への停止伝達には両マスタ側の異常集約・許可解除回路が必要。再開には異常解除後のCLR_CLKと新たなARM_CLKが必要になる。

光モードではRUNを共通条件として別々のAND回路で光とHILSを駆動する。HILSモードでは光送信を禁止し、LVDS入力で各CHの応答を模擬する。J4のPWMはLowでON、応答とREADYはLowで正常。実際の光路は模擬できない。

## Rev. 0.5の照合

J2は4番SWDIO、6番SWCLK、8番SWO、12番NRST、13番PC11受信、14番PC10送信。5・7番GND。1・2・9・10・11番は未接続。SWOとUART4はファーム設定が必要。JTAGには非対応。

NUCLEO-G474REとの違いと採用パッケージの根拠はレビュー3ページを参照。VBATにC69、VDDAにC17の10 nFを採用。光送信器3・4番をGNDとし、送受信器の固定脚5・8番を個別の電気的に独立したランドに変更した。[参照資料一覧](verification/sources_rev05.csv)
