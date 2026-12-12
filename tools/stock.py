"""Read-only production API queries. Do not log request URLs or response bodies."""
import argparse
import csv
import getpass
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import sys
import time
import tempfile
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request

CONFIG = Path.home()/'.config/pscontrol/stock.json'
KEYS = ('MOUSER_API_KEY', 'DIGIKEY_CLIENT_ID', 'DIGIKEY_CLIENT_SECRET')
DK = 'https://api.digikey.com'
MS = 'https://api.mouser.com/api/v1/search/partnumber'
JST = timezone(timedelta(hours=9))
ALIASES = {'broadcom / avago': 'broadcom', 'liteon': 'lite-on', 'ti': 'texas instruments', 'samsung': 'samsung electro-mechanics',
           'broadcom limited': 'broadcom', 'broadcom inc.': 'broadcom',
           'lite-on inc.': 'lite-on', 'traco power': 'traco power',
           'samtec inc.': 'samtec', 'littelfuse inc.': 'littelfuse',
           'nexperia usa inc.': 'nexperia', 'lite-on technology': 'lite-on'}

def setup(redo_digikey=False):
    if not sys.stdin.isatty():
        sys.exit('ご自身の端末から実行してください')
    CONFIG.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if CONFIG.exists() and CONFIG.stat().st_mode & 0o077:
        sys.exit('設定ファイルを所有者のみ読み書き可能にしてください')
    values = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    missing = KEYS[1:] if redo_digikey else [k for k in KEYS if not values.get(k)]
    if not missing:
        sys.exit('すべて設定済みです')
    for k in missing:
        value = getpass.getpass(k + (' ' if redo_digikey else ' (未取得なら空欄) ')).strip()
        if redo_digikey and not value:
            sys.exit('入力が空のため変更していません。')
        if value:
            values[k] = value
    if not any(values.get(k) for k in missing):
        sys.exit('追加の入力なし')
    if redo_digikey:
        try:
            if not token(values):
                sys.exit('認証できなかったため変更していません。')
        except (OSError, ValueError, KeyError, TypeError):
            sys.exit('DigiKeyの認証に失敗しました。入力値と接続を確認してください。設定は変更していません。')
        print('DigiKey 認証成功')
    with tempfile.NamedTemporaryFile('w', dir=CONFIG.parent, delete=False) as f:
        json.dump(values, f, indent=2)
    Path(f.name).replace(CONFIG)
    print('保存先', CONFIG)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def api(url, headers=None, data=None):
    h = {'Accept':'application/json','Cache-Control':'no-cache', **(headers or {})}
    if isinstance(data,dict):
        h['Content-Type']='application/json'
        data=json.dumps(data).encode()
    with build_opener(NoRedirect).open(Request(url,data,headers=h),timeout=15) as response:
        return json.load(response)

def token(keys):
    body = urlencode(dict(grant_type='client_credentials',client_id=keys[KEYS[1]],
                          client_secret=keys[KEYS[2]])).encode()
    return api(DK+'/v1/oauth2/token',data=body)['access_token']

def maker(name):
    name=name.strip().casefold()
    return ALIASES.get(name,name)

def direct_variants(p):
    return [v for v in p.get('ProductVariations',[])
            if not v.get('MarketPlace') and not v.get('Marketplace')]

def direct_count(p):
    # Cut tape, reels and Digi-Reel can draw on the same stock.
    if not p.get('ProductVariations'):
        return p.get('QuantityAvailable')
    values=[v.get('QuantityAvailableforPackageType') for v in direct_variants(p)]
    if not values or not all(type(q) is int and q>=0 for q in values):
        return None
    return max(values)

def lookup(vendor, row, keys, access):
    mpn=row['MPN']
    if vendor=='Mouser':
        answer=api(MS+'?'+urlencode({'apiKey':keys[KEYS[0]]}),
                   data={'SearchByPartRequest':{'mouserPartNumber':mpn,'partSearchOptions':'2'}})
        if answer.get('Errors'):
            return ['APIエラー']
        matches=[p for p in answer['SearchResults']['Parts'] if p['ManufacturerPartNumber']==mpn]
        if len(matches)!=1:
            return ['完全一致なし' if not matches else '複数候補']
        p=matches[0]
        name=p['Manufacturer']
        count=p.get('AvailabilityInStock')
        if count in (None,''):
            match=re.fullmatch(r'([0-9,]+) In Stock',p.get('Availability') or '', re.I)
            count=match[1] if match else None
        order=p['MouserPartNumber']
        link=p.get('ProductDetailUrl','')
        if p.get('RestrictionMessage'):
            return ['販売制限要確認']
    else:
        headers={'Authorization':'Bearer '+access,'X-DIGIKEY-Client-Id':keys[KEYS[1]],
                 'X-DIGIKEY-Locale-Site':'JP','X-DIGIKEY-Locale-Language':'en',
                 'X-DIGIKEY-Locale-Currency':'JPY'}
        try:
            p=api(DK+'/products/v4/search/'+quote(mpn,safe='')+'/productdetails',headers)['Product']
        except HTTPError as e:
            if e.code!=404:
                raise
            results=api(DK+'/products/v4/search/keyword',headers,{'Keywords':mpn,'Limit':50,'Offset':0})
            matches=[x for x in results['Products'] if x['ManufacturerProductNumber']==mpn
                     and maker(x['Manufacturer']['Name'])==maker(row['メーカー'])]
            if len(matches)!=1:
                return ['完全一致なし' if not matches else '複数候補']
            p=matches[0]
        if p['ManufacturerProductNumber']!=mpn:
            return ['型番不一致']
        name=p['Manufacturer']['Name']
        link=p.get('ProductUrl','')
        variants=direct_variants(p)
        count=direct_count(p)
        order=' / '.join(v['DigiKeyProductNumber'] for v in variants)
    if maker(name)!=maker(row['メーカー']):
        return ['メーカー要確認','','','',name,order,link]
    if not re.fullmatch(r'(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)',str(count)):
        return ['数量未確認','','','',name,order,link]
    qty=int(str(count).replace(',',''))
    return ['型番一致',qty,*[max(0,int(row[k])-qty) for k in ('1枚','12枚')],name,order,link]

def main():
    parser=argparse.ArgumentParser()
    options=parser.add_mutually_exclusive_group()
    options.add_argument('--setup',action='store_true')
    options.add_argument('--redo-digikey',action='store_true',help='DigiKeyの認証情報だけを再入力して認証後に保存')
    parser.add_argument('bom',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]/'pwm_card/BOM.csv')
    args=parser.parse_args()
    if args.setup or args.redo_digikey:
        return setup(args.redo_digikey)
    keys={}
    if CONFIG.exists():
        if CONFIG.stat().st_mode & 0o077:
            sys.exit('設定ファイルを所有者のみ読み書き可能にしてください')
        keys=json.loads(CONFIG.read_text())
    keys.update({k:os.environ[k] for k in KEYS if os.environ.get(k)})
    if not (keys.get(KEYS[0]) or all(keys.get(k) for k in KEYS[1:])):
        sys.exit('認証情報未設定。ご自身の端末で python3 tools/stock.py --setup を実行してください')
    digest=hashlib.sha256(args.bom.read_bytes()).hexdigest()
    with args.bom.open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    folder=args.bom.parent/'verification'
    folder.mkdir(exist_ok=True)
    path=folder/datetime.now(JST).strftime('stock_%Y%m%d_%H%M%S.csv')
    ok=0
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['MPN','販売店','処理日時(JST)','状態','API在庫数','1枚不足数','12枚不足数','回答メーカー','販売店品番候補','URL','BOM SHA256'])
        for vendor in ('Mouser','DigiKey'):
            access=None
            required=KEYS[:1] if vendor=='Mouser' else KEYS[1:]
            stop='' if all(keys.get(k) for k in required) else '未設定'
            if vendor=='DigiKey' and not stop:
                try:
                    access=token(keys)
                except Exception:
                    stop='トークン取得失敗'
            for row in rows:
                if stop:
                    result=[stop]
                else:
                    try:
                        result=lookup(vendor,row,keys,access)
                    except HTTPError as e:
                        result=['HTTP '+str(e.code)]
                        if e.code in (401,403,429):
                            stop='未照会（'+result[0]+'で中断）'
                    except (OSError,ValueError,TypeError,KeyError,AttributeError):
                        result=['通信・応答形式要確認']
                    time.sleep(2.1)
                ok+=result[0]=='型番一致'
                w.writerow([row['MPN'],vendor,datetime.now(JST).isoformat(timespec='seconds'),
                            *result,*(['']*(7-len(result))),digest])
                f.flush()
    print(path, '型番・メーカー一致かつ数量取得',ok,'/',len(rows)*2)
    return int(ok!=2*len(rows))

if __name__=='__main__':
    sys.exit(main())
