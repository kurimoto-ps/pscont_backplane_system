# 回路照合記録　2026-12-06

対象は回路図Rev. 0.1。比較元は演算子基板の実装用ネットリストと、本リポジトリのC1スロット。回路図ファイルを保存後に読み戻し、ワイヤ端点、接続点、電源記号、階層入出力、シンボルの単位・回転から端子間の接続を再構成した。対象ファイルの識別には [SHA256SUMS](SHA256SUMS) を用いる。[子基板ネットリスト](https://github.com/kurimoto-ps/jparc-fb-board/blob/8ffc1ff86d3a8252b1c35c7859f049dd370dface/verification/final_netlist.xml) · [スロット定義](../../../backplane_board/slot_links.csv)

| 対象 | 照合基準 | 回路データの結果 | 意味・残る確認 |
|---|---|---|---|
| 子基板の給電 | 子基板J7～J10の+3.3V・GNDネット | 3.3 Vは16接点。GNDは36個のG端子と8個の保持金具。リザーブ信号は全点NC | FX10Aは受け側80極2個・100極2個。嵌合番号と実装面の対応、基板間の高さ、ボス・金具・ランドは配置前に実物とメーカー推奨パターンで確認 |
| MAX 10 | DE0～DE8の9ネットについてU5のボールとJ9接点を照合 | J9の奇数67～83。8信号とPORT_DISの全経路が一致。TP11～TP18は各信号に1対1 | 方向設定、FPGAイメージ、STM32ドライバは別工程 |
| LVDS物理層 | TI SNLS044D・SNLS045C §5／§8／§11、C1の割付8行 | J2の全16信号パッドをTXまたはRXのP/Nからチェック。MISOとSLOT_OK_Nに個別100 Ω。TX2経路の未使用入力はGND、RXの未使用入力4本は開放 | 実基板の伝送波形と片線断線は要実測。[送信器](https://www.ti.com/lit/ds/symlink/ds90lv047a.pdf) · [受信器](https://www.ti.com/lit/ds/symlink/ds90lv048a.pdf) |
| 起動・許可 | TIの送受信器はいずれもEN=HかつEN*=Lで有効。NORとD-FFの真理値表 | ENを3.3 V、共通EN*を1 kΩで3.3 Vに接続。U5はPORT_DIS、HEALTH_RAW_N、REQ_Nを入力し、全てLのときだけU6のCLR*を解除。Q*はU3入力へ直結 | 机上の論理確認。電源上昇・降下、無駆動、光入力異常、再ARMの波形は要実測。[NOR §4・7](https://www.ti.com/lit/ds/symlink/sn74lvc1g27.pdf) · [D-FF §5・8](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) |
| 電源測定 | J2 a9/a10の12 Vとb9/b10の帰路。本番スロットは1 A分岐 | Q1通過後にF1・F2へ分岐。F2→JP1→J2。JP1を開いてもU1→子基板の給電は継続。入力・3.3 V・測定後12 Vを別ネットとして照合 | U1は3.3 V・2 A品。実機の最大電流とデータシートの温度ディレーティングを確認。[TRACO TSR 2 pp.1–3](https://www.tracopower.com/sites/default/files/products/datasheets/tsr2_datasheet.pdf) |
| 全端子 | 回路図9枚、実部品＋テストパッド55参照、シンボルの物理端子594点 | 366点に明示NC。接続済みネット上のNC、意図しない単独端子、階層ピン名の不一致は各0件 | 数量は演算子基板内部の部品を含まない |

## 実行した検査の範囲

閲覧用PDFは9ページすべてを回路図のワイヤ・端子・シンボル形状からベクトル描画し、縮小一覧を確認した。J9のプローブ列、LVDSのプル抵抗・終端は拡大して確認した。部品表は同じ回路図から多ユニットのコネクタを参照番号で統合して作成し、差し替え用の短絡片を付属品に加えた。

Windows版KiCad 10.0.5の標準ERCは、実行時の外部テレメトリ通信が自動承認で拒否されたため、結果を取得できていない。上表の接続検査は独立した読み戻し検査。全ページの標準ERC、基板実装、実機の停止時間・起動電流の測定は未実施。

FX10Aの4コネクタは、プラグ用パターンを受け側に流用しないためフットプリント欄を空欄にしている。他の割当済み部品では、シンボル端子番号が実際のKiCadフットプリントに存在することを照合した。ランド寸法や筐体への収まりは今回の照合範囲外。[Hirose 80極受け側](https://www.hirose.com/en/product/p/CL0570-0201-4-71) · [100極受け側](https://www.hirose.com/en/product/p/CL0570-0202-7-71) · [48極バックプレーンコネクタの確認記録](../../../backplane_board/verification/card_connectors.md)

[コンデンサ4品種の在庫掲載数・確認日](capacitor_stock_2026-12-06.md) · [全端子の接続グループ（CSV）](pin_connectivity.csv)
