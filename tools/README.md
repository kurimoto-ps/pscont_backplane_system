# 部品在庫の照会

[My Mouser の検索API](https://www.mouser.jp/ja/api-search/)でキーを申請し、[DigiKey 開発者ポータル](https://developer.digikey.com/)で本番用アプリに Product Information V4 を追加する。[Client Credentials](https://developer.digikey.com/documentation) を使う。発注機能は使用しない。

リポジトリ直下で次を実行する。

```sh
python3 tools/stock.py --setup
python3 tools/stock.py
```

初回は Mouser API Key、DigiKey Client ID、DigiKey Client Secret の順で非表示入力。サイトのログインパスワードは入力しない。認証情報はホームの ~/.config/pscontrol/stock.json に平文で保存する（所有者のみ、0600）。未取得の項目は Enter でスキップし、後日 --setup を再実行して未設定の項目だけ追加できる。保存しない場合は環境変数 MOUSER_API_KEY、DIGIKEY_CLIENT_ID、DIGIKEY_CLIENT_SECRET を利用できる。認証情報を共有、コミットしない。

DigiKey のみ再入力する場合は `python3 tools/stock.py --redo-digikey` を実行する。Client ID と Client Secret の両方を入力し、本番でトークン取得に成功した場合のみ保存する。空欄で中止できる。Mouser の設定は保持する。

既定は pwm_card/BOM.csv。各社へ型番を1件ずつ送り、verification/stock_日時.csv に出力する。元のBOMは変更しない。片方だけ設定した場合は他方を未設定と記録する。数量が全件取得できない場合は終了コード1。テストは `python3 -B -m unittest discover -s tools`。

[Mouser](https://api.mouser.com/api/docs/ui/index) の AvailabilityInStock または明示的な In Stock 表示、[DigiKey](https://developer.digikey.com/products/product-information-v4/productsearch/productdetails) の直販梱包別 QuantityAvailableforPackageType の最大値を記録する。梱包リストが空の場合のみ QuantityAvailable を参考にする。メーカー型番単位の回答で、梱包違いを加算しない。不足数はこの回答に対する計算値。日本向けの出荷可否、梱包、最小数量、注文単位、第三者在庫の有無を個別確認してからBOMの即納欄に転記する。DigiKey は日本向けを指定し、Mouser はキーに紐づく条件を確認する。処理日時は未照会行にも記録される。空欄は在庫ゼロを意味しない。
