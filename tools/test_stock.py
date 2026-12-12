import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import stock

class TestStock(unittest.TestCase):
    def test_batch(self):
        def fake(url,headers=None,data=None):
            if url.endswith('/token'):
                return {'access_token':'test'}
            if url.startswith(stock.MS):
                m=data['SearchByPartRequest']['mouserPartNumber']
                return {'SearchResults':{'Parts':[dict(ManufacturerPartNumber=m,Manufacturer='TI',
                        MouserPartNumber='example', AvailabilityInStock='0' if m=='A' else None)]}}
            if '/A/' in url:
                raise TimeoutError()
            if '/B/' in url:
                return {'Product':{'ManufacturerProductNumber':'B-other'}}
            assert '/C%2FD/' in url
            return {'Product':dict(ManufacturerProductNumber='C/D',Manufacturer={'Name':'Texas Instruments'},QuantityAvailable=13)}
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'BOM.csv'
            path.write_text('MPN,メーカー,1枚,12枚\nA,TI,1,12\nB,TI,1,12\nC/D,TI,1,12\n')
            with patch.object(stock,'CONFIG',Path(d)/'none'), patch.object(stock,'api',fake), \
                 patch.dict(stock.os.environ,{k:'test' for k in stock.KEYS}), \
                 patch.object(stock.time,'sleep'),patch.object(stock.sys,'argv',['stock',str(path)]):
                self.assertEqual(stock.main(),1)
            with next((path.parent/'verification').glob('*.csv')).open(encoding='utf-8-sig') as f:
                rows=list(csv.DictReader(f))
            self.assertEqual([r['API在庫数'] for r in rows],['0','','','','','13'])
            self.assertEqual([r['12枚不足数'] for r in rows],['12','','','','','0'])
            self.assertEqual(rows[4]['状態'],'型番不一致')
            self.assertNotIn('test',str(rows))

    def test_redo_digikey(self):
        with tempfile.TemporaryDirectory() as d, patch.object(stock,'CONFIG',Path(d)/'stock.json'), patch.object(stock.sys.stdin,'isatty',return_value=True):
            original = dict(zip(stock.KEYS,['m','old','old']))
            stock.CONFIG.write_text(stock.json.dumps(original))
            stock.CONFIG.chmod(0o600)
            with patch.object(stock.getpass,'getpass',side_effect=['id','bad','id','','id','new']), patch.object(stock,'token',side_effect=[OSError(),'ok']):
                for _ in range(2):
                    with self.assertRaises(SystemExit):
                        stock.setup(True)
                    self.assertEqual(stock.json.loads(stock.CONFIG.read_text()),original)
                stock.setup(True)
                self.assertEqual(stock.json.loads(stock.CONFIG.read_text()),dict(zip(stock.KEYS,['m','id','new'])))
                self.assertEqual(stock.CONFIG.stat().st_mode & 0o777,0o600)

    def test_direct_stock(self):
        def count(*nums):
            return stock.direct_count({'ProductVariations':[
                {'QuantityAvailableforPackageType':n} for n in nums]+[
                {'MarketPlace':True,'QuantityAvailableforPackageType':500}]})
        self.assertEqual(count(0,0),0)
        self.assertEqual(count(200,230,230),230)
        self.assertIsNone(count(None))
        self.assertIsNone(count())
