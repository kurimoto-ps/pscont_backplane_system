# PWM6 Rev. 0.5　照合範囲

2026-12-12 JST、KiCad CLI 10.0.4、標準ライブラリ10.0.8。[対象SHA-256](SHA256SUMS)・[ERC](erc.rpt)・[ネットリスト](pwm6.xml)・[検査出力](check.txt)。

- [設計根拠とセルフレビュー](../PWM6_design_review.pdf) と [メーカー資料](sources_rev05.csv)。ERCエラー0、警告0。単独グローバルラベル、4方向交点、SPICE、フットプリントフィルタの4種は対象外。回路図200部品、NC込み1002端子、接続ネット182。
- [check.py](check.py) はXMLとランド番号、アダプタ、終端、主要信号を照合。[xref.py](xref.py) は332か所、145信号のページ参照差分0。[review_logic.py](review_logic.py) は電源、コネクタ、選択と禁止論理、光回路、BOM、先行1マスターの96対を照合。論理は定常状態に限る。
- 回路図PDF全12ページを縮小目視し、3ページを拡大確認。全細部・全寸法・全品のメーカー図面照合は未完。PCB、DRC、製造出力、実機試験なし。
- [在庫](inventory_rev05.csv) は12月12日16:01～16:09頃（JST）に公式APIで両社を照会。短絡片含め31型番・12枚2412点。26型番は両社、3型番はMouser、2型番はDigiKeyで必要数を確認。F1のDigiKey空欄は型番未一致。在庫確保・発注なし。旧版の選定記録は当時の回路に対するもの。

| 対象 | メーカー指定 | 配布データ | 実際の基板データ | 差 | 影響 |
|---|---|---|---|---|---|
| J1 | 09231486921 | [既存の寸法記録](../../backplane_board/verification/card_connectors.md) | PCBなし。回路図で48極を照合 | 現物寸法未判定 | 穴、固定部、板端と嵌合を再確認 |
| J2 | Samtec Rev H 図1・2 | 専用14極 | PCBなし | 旧5極を置換 | 位置決め穴とケーブルの向きを確認 |
| U29等 HFBR | AV02-3283EN pp.4–5、15、17 | 標準5/6、専用5/8 | PCBなし | 固定部を独立ランドとした | 固定脚の注記、基板端と穴径を現物照合 |
| U3 | ST DS12288 図9・72 | 標準品はパッド長1.6 mm | PCBなし。専用品を作成 | 推奨1.2 mmへ | 実装データで再検査 |

基板ディレクトリで、リポジトリの[検査手順](../../DESIGN_RULES.md)に沿ってXMLを出力後、KiCad 10のフットプリントパスを環境変数 KICAD10_FOOTPRINT_DIR に設定して `python3 verification/check.py` 、`python3 verification/xref.py`、`python3 verification/review_logic.py`、`python3 verification/mcu_timing.py` を実行する。
