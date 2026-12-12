"""Build the Japanese review PDF from common dimensions and CAD PNGs."""
from dimensions import *
import os,math
import pymupdf as pdf
tmp=Path(os.environ.get('SHALLOW_WORK',str(ROOT/'_review')))
doc=pdf.open();WIDTH,HEI=1120,748
fonts=[r'C:\Windows\Fonts\meiryo.ttc',r'C:\Windows\Fonts\meiryob.ttc']
metrics=[pdf.Font(fontfile=f) for f in fonts]
ink='193747';gray='47626C';light='CBDADE';blue='255C85';green='177665';och='9A6423';white='FFFFFF'
def rgb(c):return tuple(int(c[k:k+2],16)/255 for k in (0,2,4))
def txt(x,y,s,n=16,c=ink,b=False,align=0):
    wid=metrics[int(b)].text_length(s,fontsize=n)
    x-=wid*align
    assert -.1<=x and x+wid<WIDTH+.1 and 0<y<HEI,(s,wid,x,y)
    p.insert_text((x,y),s,fontname=('J','B')[int(b)],fontsize=n,color=rgb(c))
def line(x,y,u,v,c=light,w=1):p.draw_line((x,y),(u,v),color=rgb(c),width=w)
def rect(x,y,w,h,c,edge=None):p.draw_rect(pdf.Rect(x,y,x+w,y+h),color=rgb(edge) if edge else None,fill=rgb(c) if c else None,width=1)
def dot(x,y,r,c,fill=True):p.draw_circle((x,y),r,color=rgb(c),fill=rgb(c) if fill else None,width=.7)
def lines(x,y,ls,n=16,dy=27):
    for i,s in enumerate(ls):txt(x,y+i*dy,s,n)
def img(n,box):p.insert_image(pdf.Rect(*box),filename=str(tmp/(n+'.png')),keep_proportion=True)
def section(x,y,s):txt(x,y,s,22,green,True)
def page(i,t,sub):
    global p
    p=doc.new_page(width=WIDTH,height=HEI)
    for k,j in enumerate(('J','B')):p.insert_font(fontname=j,fontfile=fonts[k])
    txt(30,32,'電磁石電源制御クレート   /   機構設計',14,gray,True)
    txt(1090,32,'試作見積用     2026.11.25',14,gray,False,1)
    txt(28,83,t,34,ink,True);txt(30,117,sub,17,gray)
    line(30,133,1090,133);line(30,707,1090,707)
    txt(30,730,'PSCONT   /   6U・84 HP   /   寸法単位 mm',12,gray);txt(1090,730,'機構レビュー     '+str(i)+' / 6',12,gray,False,1)
def table(x,y,widths,rows,ht=43,size=15):
    for j,row in enumerate(rows):
        xx=x
        for k,(v,w) in enumerate(zip(row,widths)):
            rect(xx,y+j*ht,w,ht,('DCEAE9' if j==0 else ('F2F6F7' if j%2 else 'FFFFFF')))
            txt(xx+8,y+j*ht+ht*.66,v,size,ink,j==0)
            xx+=w
        line(x,y+(j+1)*ht,xx,y+(j+1)*ht)
page(1,'外部12 V給電の浅型クレート','1枚のバックプレンにコンバータ系Aとチョッパ系Bを収容。前面の連続した8 HPを将来用に確保する。')
img('front',(22,145,564,520));img('rear',(560,145,1100,520))
section(40,537,'正面側から');section(575,537,'背面側から')
lines(40,568,['16枚のカードを上下32本の既製ガイドで案内する。','中央の緑はバックプレン、薄黄色は18個の受け。'],16,28)
lines(575,568,['青灰色の縦材はコネクタ近傍の挿抜荷重を受ける。','右下の緑の端子台に外部スイッチング電源から給電する。'],16,28)
rect(38,630,1044,51,'EDF5F3')
txt(53,663,'ラック取付面 → 板金後端  200.00',19,green,True);txt(588,663,'ラック取付面 → 端子台後端  194.84',19,green,True)
page(2,'正面から見た基板外形と受けの配置','左下の2極端子台は基板裏面に実装。ラック座標はXが右、Zが上。孔・コネクタの全座標はCSVに収録する。')
x0,y0,sc=55.,593.,1.77
def xx(v):return x0+v*sc
def yy(v):return y0-v*sc
rect(xx(X0),yy(Z0+H),W*sc,H*sc,'E5F1EC','448C79')
for s,x,z,m in SOCKETS:
    w,h=(16,94.9) if m else (10.6,55.)
    rect(xx(x-w/2),yy(z+h/2),sc*w,sc*h,'E1CD98','988350')
for x,z in FIX:dot(xx(x),yy(z),2.4,blue)
rect(xx(J1X-7.62),yy(J1Z+6),11*sc,11.2*sc,'6AA757',green)
for s,hp,hpw,g in SLOTS:
    txt(xx(hp*HP+7),581,s.split('-')[1],11,ink,True,.5)
for a,b,col,label in [(0,2,'CBD1D4',''),(2,10,'CBD8DB','予約'),(10,46,'CDE1EE','A  コンバータ'),(46,82,'D1E6DB','B  チョッパ'),(82,84,'CBD1D4','')]:
    rect(xx(a*HP),597,(b-a)*HP*sc,28,col)
    if label:txt((xx(a*HP)+xx(b*HP))/2,617,label,13,ink,True,.5)
txt(55,658,'PCB   425.28 × 233.35 × t1.60     四隅 C2',22,green,True)
txt(55,688,'青点  φ3.2支持孔     黄  カード側受け     緑  J1裏面',15,gray)
section(840,179,'カード実装')
lines(840,221,['A、Bとも各36 HP。','マスター 8 HP ×1','PWM 4 HP ×6','DAC 4 HP ×1'],16,31)
section(840,395,'受けの中心 Z')
lines(840,432,['マスター上   200.025','マスター下     66.675','PWM・DAC   133.350'],16,30)
txt(840,575,'左右端は各2 HP。',15,gray)
txt(840,605,'予約幅は連続8 HP。',15,gray)
page(3,'奥行と背面端子台','ラック耳の裏面をY=0とする。200 mmは据付時の板金寸法で、配線と工具は別に空間を取る。')
section(43,175,'側断面   前面 → 背面')
ax,ay,fac=52,476,2.33
def dx(y):return ax+y*fac
def dz(z):return ay-z*1.10
rect(dx(0),dz(10.4),200*fac,4,'8296A7');rect(dx(0),dz(256.3),200*fac,4,'8296A7')
rect(dx(20),dz(18.4),143*fac,7,'374953');rect(dx(20),dz(256.3),143*fac,7,'374953')
rect(dx(2),dz(247),160*fac,(247-20)*1.10,'D4E7DF','8BAB9C')
rect(dx(BP_Y),dz(Z0+H),4,H*1.10,'25755E')
rect(dx(RIB_Y),dz(246),RIB_D*fac,240,'CFD9E1','869CAD')
rect(dx(176.84),dz(77.9),18*fac,12.4,'348E55','23633B')
txt(dx(34),dz(125),'160 mmカード',19,green,True)
for i,(v,label,c) in enumerate([(0,'取付面   0',ink),(175.24,'PCB表   175.24',green),(194.84,'J1後端   194.84',green),(200.,'板金後端   200.00',blue)]):
    if i==0:
        line(dx(v),ay-279,dx(v),ay+35,c);txt(47,511,label,14,c,True)
    else:
        base=ay+31+i*27
        line(dx(v),ay-3,dx(v),base,c);line(dx(v)-75,base,dx(v),base,c)
        txt(dx(v)-80,base+4,label,14,c,True,1)
txt(52,652,'図の補強材とJ1は別のX断面を重ねて表示。',14,gray)
section(568,175,'J1  Phoenix Contact 1711725')
table(568,202,[154,346],[['項目','設計値'],['受電','外部DC 12 V、2極1個'],['型式','MKDS 3/ 2-5,08、5.08 mmピッチ'],['端子の仕様','公称24 A、2.5 mm²、0.5～0.6 N·m'],['極性','1番 +12 V、2番 0 V'],['取付','部品は裏面、はんだ面はカード側。下入線。']],41,14)
lines(568,489,['結束バンドで近傍の側板に固定し、配線の力を逃がす。','配線込みの奥行は215～225 mmを仮置き。','端子ねじ操作には背面約60 mmの一時空間を見込む。','現地ケーブルの曲げとラック背面扉の位置で確定する。'],15,29)
txt(568,655,'負荷予算  2系統計9.7 A ／ 感度ケース11.2 A',16,blue,True)
page(4,'ガイドとバックプレンの挿抜支持','ガイドはカードを案内し、上下の前板ねじでカードを固定する。基板は受けの両側で支持する。')
section(37,176,'市販ガイド  タカチ KL-N143')
table(37,195,[158,321],[['寸法','組付け値'],['本数','16スロット × 上下2本 = 32本'],['長さ・取付穴','143、φ4 × 2、ピッチ121'],['穴の奥行位置','Y=31、152    取付板 t2.0'],['溝幅／溝深さ','2.1 ／ 2.0'],['上下溝底の間隔','233.85（基板高233.35）'],['前板ねじ','M2.5 × 0.45、上・下各1本']],38,14)
section(560,176,'マスター挿抜時の荷重経路')
ys=[219,273,327,381]
for i,(num,lab) in enumerate([('1','上・下の160極受け  各160 N'),('2','各受け両脇の4点 → 6 mmカラー'),('3','折返し付きの縦補強材 → 上下トレイ'),('4','側板と一体のラック耳 → 左右の支柱')]):
    dot(576,ys[i]-5,15,green);txt(576,ys[i],num,14,white,True,.5);txt(601,ys[i]+1,lab,17,ink,i==0)
    if i<3:line(576,ys[i]+11,576,ys[i+1]-21,green,1.5)
section(38,506,'支持材のたわみ概算')
lines(38,541,['マスター1枚を320 Nで挿す条件。左右の縦材が均等に受け、各材に80 Nずつ2点で作用すると、', '縦材中央の計算変位は0.21 mm。片側の縦材だけで荷重を受けると0.42 mm。', '計算は支点間245.85 mmの単純支持梁。断面は2 × 13 mmの折返し直線部2枚だけを算入した。', '初号機で、実カード挿抜時の受け中央とラック耳の相対変位、除荷後の残留変形を測定する。'],17,32)
page(5,'板金の手配と初号機の確認','板金はSPCC t2.0、内曲げR2、三価クロメート白。ミスミmeviy用に曲げ後の形状を単品STEPで用意した。')
table(35,157,[128,294,68,552],[['図番','品名','数量','加工・組立の指定'],['SH01 / 04','上下ガイドトレイ','各1','ガイドφ4、縦材・前板固定バーφ3.4。長穴は自然通風用。'],['SH02 / 05','ラック耳一体の左右側板','各1','ラック固定は左右各4本。側板の縦長穴でトレイ高さ調整。'],['SH03','縦補強材','20','同一品。浅い溝と上下曲げが加工可能か初回見積で確認。'],['SH06 / 07','上下の前板固定バー','各1','前面のφ2.05表現をM2.5通しタップに指定。各16穴。'],['購入品','KL-N143 ／ J1','32 / 1','ガイドは20本入2袋。部品・締結具・購入リンクはBOMに収録。']],43,15)
section(40,463,'組立順')
lines(40,499,['① 前板バー・ガイド・上下トレイ・側板を仮組み。','② 作業台でバックプレン・カラー・縦材を組む。','③ ②を背面から収め、縦材の上下端をトレイに固定。','④ 現物カードで着座と同時嵌合を確認し、本締め。'],15,29)
section(605,463,'初号機で照合する箇所')
lines(605,499,['ラックの支柱内幅・穴位置、奥行と背面配線。','ガイド上下の平行度、前板の着座、コネクタ偏芯。','マスター挿抜時の全体変位とラック耳の保持。','上下に隣接機器がある状態で満載時の温度上昇。'],15,29)
txt(40,665,'板金26点、板金質量 約7.5 kg。単品の加工可否と価格は見積時に確定する。',17,green,True)
page(6,'端子台まわりと板金の寸法基準','背面の給電部のみを切り出した組立図。端子ねじの正面を開け、配線時の力は端子台近傍の4点で受ける。')
img('terminal_detail',(25,146,540,522))
section(43,560,'J1  背面からの拡大')
lines(43,596,['緑は端子台とバックプレン、青灰は支持材。','背面から見て左が1番（+12 V）、右が2番（0 V）。','電線は下から挿入し、結束後に端子ねじを締める。'],15,29)
section(560,174,'SH03  縦補強材')
table(560,196,[190,316],[['箇所','寸法・位置'],['断面外幅 × 奥行','14.50 × 17.00、板厚2.00'],['上下トレイ間','245.85、端部取付穴 φ3.4'],['端部固定の奥行','Y=193.34、上下各1本のM3'],['PCB支持孔','φ3.2、カラー外径6 × 長さ6'],['J1近傍の支持点','X=10.00／50.45、Z=58.00／85.00']],39,14)
section(560,491,'組付け時の測定目標')
lines(560,527,['上下ガイドのX芯ずれ  0.20 mm以内','ラック取付面からPCB表  175.24 ±0.30 mm','320 N負荷時の全体変位  0.50 mm以下（暫定）','除荷後の残留変形  0.10 mm以下（暫定）'],15,28)
txt(560,664,'測定目標は初号機の嵌合試験で確定する。',14,gray)
doc.set_metadata({'title':'6U外部12 V給電バックプレン筐体 機構設計','author':'PSCONT'})
doc.subset_fonts();doc.save(ROOT/'shallow_200_review.pdf',garbage=4,deflate=True)
