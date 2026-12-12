"""Render Rev. 0.5 with python3-cairo, python3-gi-cairo, Pango and Noto Sans CJK JP."""
import cairo,gi
from pathlib import Path
gi.require_version('Pango','1.0')
gi.require_version('PangoCairo','1.0')
from gi.repository import Pango,PangoCairo
repo=Path(__file__).resolve().parents[1]
s=cairo.PDFSurface(str(repo/'PWM6_design_review.pdf'),596,842)
s.set_metadata(cairo.PDF_METADATA_TITLE,'PWM6｜回路設計の根拠とセルフレビュー　Rev. 0.5')
c=cairo.Context(s)
navy='16354A';ink='1B3541';teal='006E6A';grey='516976';pale='E7F4F0';orange='9B410F';white='FFFFFF'
def color(col):
 c.set_source_rgb(*(int(col[i:i+2],16)/255 for i in (0,2,4)))
def rect(x,y,w,h,col):
 color(col);c.rectangle(x,y,w,h);c.fill()
def label(x,y,w,t,size=10,col=ink,b=False,show=True):
 lay=PangoCairo.create_layout(c);lay.set_width(w*1024);lay.set_wrap(Pango.WrapMode.WORD_CHAR)
 f=Pango.FontDescription('Noto Sans CJK JP');f.set_absolute_size(size*1024)
 if b:f.set_weight(Pango.Weight.BOLD)
 lay.set_font_description(f);lay.set_spacing(2*1024);lay.set_text(t,-1)
 if show:
  color(col);c.move_to(x,y);PangoCairo.show_layout(c,lay)
 return lay.get_pixel_size()[1]
page=0
def title(t,sub):
 global page,y
 if page:end()
 page+=1
 s.add_outline(cairo.PDF_OUTLINE_ROOT,f'{page:02}  {t}',f'page={page}',0)
 rect(0,0,596,7,teal)
 label(36,23,408,'PSCONT     /     PWM6       回路設計の根拠とセルフレビュー',10,teal,True)
 label(449,23,128,'REV. 0.5    /    2026.12.12',9,grey)
 label(35,50,72,f'{page:02}',28,teal,True)
 label(92,53,468,t,21,navy,True)
 y=101
 h=label(48,y+8,496,sub,11,show=False,b=True)
 rect(36,y,524,h+18,pale);rect(36,y,3,h+18,teal)
 label(48,y+8,496,sub,11,teal,True)
 y+=h+31
def end():
 print(page,round(y));assert y<797,(page,y)
 rect(36,800,524,1,'BDD1D3')
 label(36,807,454,'図面 '+(f'{page:02}  /  pwm6.pdf' if page<13 else '共通  /  PWM6')+'        •        模擬負荷での評価用     ｜     製造・実機運転の承認前',8.6,grey)
 label(514,806,60,f'{page:02} / 14',9,teal,True)
 c.show_page()
def h(t):
 global y
 y+=3;y+=label(36,y,520,t,12.8,navy,True)+5
def p(t):
 global y
 y+=label(36,y,524,t,10.25)+8
def warn(t):
 global y
 ht=label(48,y+8,498,t,10,show=False)
 rect(36,y,524,ht+17,'FFF2E6');rect(36,y,3,ht+17,'C75C19')
 label(48,y+8,498,t,10,orange);y+=ht+26
def tbl(widths,rows,size=9.6):
 global y
 assert sum(widths)==524
 for j,line in enumerate(rows.split('\n')):
  vals=line.split('|');assert len(vals)==len(widths),line
  ht=max(label(0,0,w-14,t,size,b=not j,show=False) for w,t in zip(widths,vals))+10
  rect(36,y,524,ht,navy if not j else ('F0F5F7' if j%2 else 'F8FAFB'))
  x=36
  for i,(w,t) in enumerate(zip(widths,vals)):
   label(x+7,y+4,w-14,t,size,white if not j else ink,not j)
   x+=w
  y+=ht
 y+=9
def path(*names):
 global y
 w=(524-14*(len(names)-1))/len(names)
 for i,t in enumerate(names):
  x=36+(w+14)*i
  rect(x,y,w,32,teal if i==0 else navy)
  label(x+6,y+8,w-10,t,9,white,True)
  if i:label(x-13,y+6,14,'→',11,teal)
 y+=45
def src(t):
 global y
 y+=label(36,y,524,'根拠   '+t,8.8,grey)+7

title('6 CH PWMカードのレビュー要点','結論　通常電源下の静的な許可論理は成立。電源異常時の光出力とクレート全体の停止時間には、実機接続前に解決すべき項目が残る。')
p('この文書の1～12ページは、回路図の同じ番号に対応する。13ページに試験手順、14ページに資料へのリンクをまとめた。対象はKiCad 10のpwm6、200部品と短絡片1個。PCBは未作成。')
path('J1  指令・同期','U3  3組のPWM','許可・禁止回路','光6本 / J4 LVDS')
h('優先してレビューする4点')
tbl([92,248,184],'''対象|確認したこと|判断・確認先
電源容量 02|消光時にも電流が流れる。5 V系の一部だけで従来の4 W枠を超え得る。|上流0.50 A枠と1 Aヒューズの協調を再評価。全枚同時起動を含める。
電源異常 07–11|5 Vの正常判定がRUNに入っていない。受信器の電源断と受光を区別できないおそれ。|電源低下・復帰で誤発光と自動再開を防ぐ。要回路検討。
全12枚停止 04–08|カード内の禁止と異常通知はハード処理。A/Bマスター間の相互停止回路は本図面の範囲外。|両方向の停止回路、許容時間、最遠端の測定点を確定。
光路 09–11|送信はLED発光が指令ONという仮定。応答は正常時連続受光。|ゲート側の受光極性・光損失・最小パルスを模擬負荷で確認。''')
h('図面を確認する順序')
p('03でU3とJ2、04でマスターとの信号、05～07で故障保持と再始動条件を追う。08から光送信09・10とHILS 12へ分岐する。応答11・12は05へ戻る。')
p('基準を区別する。仕様値は1～2 kHz、0～20 µsを100 ns刻み、S1/S4同一duty・180°差、ソフトを介さない全12枚停止。16 MHz、SPIフレーム長、試験コネクタは設計案。')
warn('判定の範囲　ERCとネットリストの論理検査は、速度・異常時の電圧・実装可能性を保証しない。特に「発光が止まる」と「実際の主回路が安全になる」は別々に確認する。')
src('pwm_card/verification のcheck.txt、erc.rpt、pins.csv、SHA256SUMS。比較対象は試験アダプタ、先行1マスター版バックプレーン、提供図TEP518B 2/2。')

title('電源変換と入力保護','J1の12 VをF1で分岐前に保護。3.3 Vの論理系と5 Vの光系を別電源に分ける。GNDは共通。')
tbl([105,152,267],'''回路|選定値|設計の意図と確認点
J1 / F1|a9・a10、0451001.MRL 1 A|b9・b10が主帰路。C1 4.7 µF、C2 100 nFはヒューズ後。25 V定格を超える入力過渡に注意。
U1 / D1|TSR 1-2433、3.3 V 1 A|MCU、LVDS、LVCロジック。C3、C4で出力を平滑化。R1は1 kΩ。D1は通電表示。
U2 / D2|TSR 2-2450、5 V 2 A|光送受信器、SN75451B、AHCT。C5、C6とR2 1 kΩ。LEDが点灯しても許容電圧内とは限らない。''')
h('停止時を含む負荷の試算')
p('消光時はSN75451BがLEDをバイパスする。5.25 V、抵抗−1%、出力電圧を0 Vとして、1 CHの抵抗電流を5.25 / (63.46 × 0.99) = 83.6 mAと置く。')
tbl([184,166,174],'''試算対象|計算|概算
送信6組の抵抗とIC|5.25 × 6 × (0.0836 + 0.065)|4.68 W
受信6組のIC電流|5.25 × 6 × 0.010|0.315 W。出力負荷分は別
3.3 Vの仮置き|3.3 × 0.25|0.825 W。要実測
部分合計の入力電流|5.82 / (10.8 × 0.85)|約0.634 A。従来枠0.50 A超''')
p('電流値は異なる試験条件から集めた見積り。SN75451Bの65 mAは全入力L条件。LVDS送信3個×30 mA、受信4個×15 mA、MCUとロジックを念頭に3.3 V系を仮置きした。LED、受信プルアップ、AHCT、スイッチング分等を含む厳密な最大値ではない。')
warn('既存バックプレーンの条件は4 W/枚、10.8 V以上、効率85%、分岐0.50 A。仮に6 W/枚とすると12枚と10 Wのマスター2枚で約108 W入力。ファンと突入の余裕は別。1 A速断同士の選択遮断も未確認。定格だけを増やさず、実負荷とI²tを測定する。')
src('TRACO TSR 1/2 Model Selection、TI SLRS021E §6.4、Broadcom p.18、DS90LV047A/048A §6.5、backplane_board/README.md §5。')

title('MCU・電源端子・STLINK-V3SET','U3はSTM32G474VBT6。PA13/PA14のSWD、PB3のSWO、PC10/PC11のUART4をJ2に集約した。')
h('J2　ピン番号と接続先（表の並びは実装方向を示さない）')
tbl([37,199,37,251],'''奇数|接続|偶数|接続
1|予約、開放|2|予約、開放
3|T_VCC / 3V3 電圧検出|4|SWDIO / PA13・76番
5|GND|6|SWCLK / PA14・77番
7|GND|8|SWO / PB3・90番
9|JRCLK未使用|10|JTDI未使用
11|GNDDetect未使用、開放|12|NRST / PG10・14番
13|VCP_RX / PC11・80番、MCU入力|14|VCP_TX / PC10・79番、MCU出力''',9.2)
p('J2はSamtec FTSH-107-01-L-DV-K-A、2列7極、1.27 mm。STDC14同士のケーブルを使う。3番はターゲット電圧検出。J1から給電する。逆挿し防止の囲いはないので、1番とケーブルの識別線を照合。JTAG未対応。UART4とSWOはファーム設定が必要。')
h('Nucleoと採用品の違い')
p('NUCLEO-G474RE（MB1367）は64極、今回のU3は100極。Nucleoで仮想COMに使うPA2/PA3は本カードでCLR_CLK/MCU_OKに使用するため、PC10/PC11に振り替えた。VDD、NRST、BOOTは採用品の図面に合わせた。')
tbl([121,403],'''U3端子|根拠と実装
24,49,64,75,100|VDDにC8/9/68/12/13各100 nF。C11/15/19に4.7 µF、C10に1 µF。近接配置と実効容量を確認。
6,35,36,37|VBATにC69 100 nF。VSSAはGND。VREF+はC16/14の100 nF＋1 µF、VDDAはC17/18の10 nF＋1 µF。外部3.3 V使用時はVREFBUF出力禁止。
14,95|R4 10 kΩとC7 100 nFでNRST。R3 10 kΩでBOOT0をLに保持。オプションバイトの起動設定も照合。''',9.1)
src('UM2448 Rev 9 表6、AN5093 §2.1、表5・8、§7.4。DS12288 図9・16を優先。Samtec Rev H 図1・2。')

title('J1・マスター通信・外部同期','LVDSを各スロット専用の点対点配線で使う。データや同期が共通でも、出力同士を直接束ねない。')
path('マスター 6対','J1 a/b 1～5,8','U4・U5 受信','U3 / U8')
tbl([87,135,302],'''J1 列番号|信号|受け渡しと終端
1・2|REFCLK / SYNC|U4 → PF0(12) / PB6(93)。R16、R17。16 MHz連続と開始パルスを分離する。
3・4・5|SCLK / CS_N / MOSI|U4・U5 → PA5 / PA4 / PA7。R18～20。R5でCS_Nをプルアップ。
6・7|MISO / SLOT_OK_N|PA6、U8 → U6。終端はマスター側。R22はMISOの浮き防止。R24は正常通知を無効側へ引く。
8|RUN_PERMIT_N|U5 → PERMIT_N → U8、U3。R21終端、R23プルアップ。Lのみ許可。
その他|12 V・帰路・予約|a9/10が12 V、b9/10とc1～8がGND。予約20接点は未接続。''')
h('物理層と通信余裕')
p('a=P、b=N。100 Ωは受信端に各1個。U4/U5はDS90LV048A、U6はDS90LV047A。3.3 V動作、EN=H、反転EN=L。C20～22は各100 nF。U6のMISOは常時駆動のため、他カードのMISOと共有不可。先行バックプレーン12スロット計96対と試験アダプタ48端子を照合した。')
p('REFCLKはPF0のHSE bypass入力。VDD=3.6 Vで入力H下限2.52 V、受信器の出力H下限2.7 Vとの差は0.18 V。16 MHz・50%の片側31.25 nsに対しRange 1の最小幅7 ns。リンギングや負荷を含めてPF0で測る。')
p('SPI1は運転中にduty、停止中は設定と異常ログ。16 MHzで仮に64 bitなら4 µs。APB2=160 MHzでNSSの最小セットアップ25 ns、ホールド12.5 ns。MISO往復は別計算。診断は2 MHz案から評価する。')
warn('受信器の開放時Hは、全ての片線断・対地短絡・外部同相電圧を保証しない。PERMIT_Nの固着Lや、欠落カードの戻り線の処理もマスター側で試験する。')
src('DS12288 表39・89、DS90LV048A §6.5、§8.3.1、DS90LV047A §5、backplane_board/slot_links.csv。')

title('光応答とHILSの選択','J3の選択とREADYをハードウェアで判定。光とHILSの応答を混ぜず、選択不正時の再起動も禁止する。')
path('J3 REAL / TEST','U8・U17 条件生成','U9・U10 選択','GOOD1～6')
tbl([68,68,106,134,148],'''REAL|TEST|J3|選択応答|運転の前提
0|0|短絡片なし|光を参照|MODE_OK=0
1|0|1–2|OPTOK1～6|実機モード
0|1|2–3|SIMOK1～6|SIM_RDY=1が必要
1|1|誤短絡|HILSを参照|MODE_OK=0''')
h('判断の流れ')
p('J3中央は3V3。R25とR26を各10 kΩでGNDへ引き、短絡片の脱落を検出する。D5の表示だけでモードを決めない。U8はTEST、REAL、RX_RDY_Nの反転に加え、許可入力と状態出力の極性を変換する。')
p('U7はHILS応答の負論理を反転。U9/U10はストローブをL固定し、TEST=LでA、HでBを選ぶ。U9はCH1～4、U10はCH5・6と有効モードを選ぶ。未使用入力はGND。C23～26、C33は100 nF。')
tbl([135,389],'''ネット|正論理の式
REAL_VALID|REAL AND NOT TEST
TEST_VALID|TEST AND NOT REAL AND NOT RX_RDY_N
MODE_OK|TESTがHならTEST_VALID、LならREAL_VALID
READY|MODE_OK AND MCU_OK''')
warn('通電中の差し替えは禁止。両入力とセレクタの遅延差に対する無瞬断切替回路はない。HILS試験では光ファイバを外し、選択中とREADY解除時の両方で送光がないことを確認する。')
src('TI SN74LVC157A SCAS292S §6.3、Nexperia 74LVC14A、74LVC08A。review_logic.pyでREAL、TEST、READY系と光・模擬の全12入力を走査。')

title('6 CHの異常保持と再始動','各チャネルの応答を非同期クリアに入れ、断光が解消しても履歴を残す。再始動用のU20は別に保持する。')
path('GOODn 低下','U11～16 非同期CLR','OKn=0 / FLTn=1','U18・U19 集約')
h('U11～U16　SN74LVC1G74DCUT')
p('DとPRE_NをHに固定。正常時にCLR_CLKの立上がりでQを1にする。名称のCLR_CLKは「異常履歴を解除するクロック」で、ICの非同期クリア端子にはGOODnが入る。反転出力FLT1～6はPC0～3、PA0～1へ接続する。')
tbl([95,144,84,84,117],'''GOODn|CLR_CLK|OKn|FLTn|結果
0|任意|0|1|異常が優先
1|立上がりなし|保持|保持|復光だけでは復帰しない
1|有効な立上がり|1|0|故障記録を消去''')
h('U18～U20　異常の集約と運転記憶')
p('U18がOK12、OK34、OK56とOK14を作り、U19でALL_GOODにまとめる。U20はD=H、PRE_N=H、CLR_N=ARM_EN、CLK=ARM_CLK。許可が消えるとARMEDは非同期で0に戻る。C27～32、C34～36は各ICのバイパス。')
tbl([132,392],'''復帰順序|停止を維持したまま行うこと
1  読出し|PERMIT_NをHで保持。カード番号とFLT1～6、モード、通信状態を保存する。
2  異常解除|正常応答が安定した後にCLR_CLKを1回与える。残留異常、READY、WD_OKを確認。
3  運転開始|新しい指令と同期成立を確認。全カードで許可成立後にARM_CLKを与える。''')
warn('電源投入時のQ初期値は保証しない。CLR_CLKは6 CH共通なので記録前に発行しない。運転許可の直後はクリア解除とクロックの間隔、異常パルスの最小幅を確認する。全電源喪失時は履歴を保持できない。')
src('TI SN74LVC1G74 SCES794G 図5-1、§6.6・6.7、SN74LVC1G123 SCES586E。Nexperia 74LVC08A。')

title('停止経路・生存監視・表示','局所故障とマスターからの禁止は組み合わせ論理で出力を遮断する。U21の監視タイマは補助機能。')
tbl([132,242,150],'''信号|回路式|用途
LIVE|READY AND WD_OK|モードとMCU状態
LOCAL_OK|LIVE AND ALL_GOOD|自カード正常
SLOT_OK_N|NOT LOCAL_OK|マスターへの異常通知
ARM_EN|LOCAL_OK AND NOT PERMIT_N|U20の非同期解除条件
RUN|ARMED AND ARM_EN|光・HILS共通
OPT_EN|RUN AND REAL_VALID|実機モードのみ光許可''')
p('SLOT_OK_NをPERMIT_Nから独立させ、全カード停止指令の後も元の異常スロットを区別する。マスターで最初の異常をラッチする。MCU_OKを一斉に落とす前に記録が必要。')
h('U21の1 ms級タイマ')
p('A=L、B=HEART、CLR_N=MCU_OK。R27 10 kΩ、C38 100 nF。データシートの同条件は約1～1.1 ms。R28はWD_OKのプルダウン。HEART周期は部品誤差、直流バイアス、温度を含めた最短パルスより短くする。初期化時はHEART=Lを先に確定し、CLR解除自体による意図しないトリガを避ける。')
p('R29～31は各1 kΩ。D3=RUN、D4=LOCAL_OK、D5=TEST。C37とC39はU21・U22用。LED表示を実際のゲート状態の証拠として扱わない。')
warn('要対策　REFCLK断を直接検出する回路はない。CPU停止後も別クロックやタイマでHEARTを出し続ける実装では異常を検出できない。通信・基準クロックの監視責任と停止期限を別途定め、必要ならマスター側の独立監視から許可を直接解除する。')
src('SCES586E §5.8・§8、SCES794G、Nexperia 74LVC08A、74LVC14A。異常入力が短すぎる場合の振る舞いは未測定。')

title('出力分配とPWMの生成','三相では相補3組。チョッパでは同じdutyを半周期ずらして出力する。抑止後の論理を光と電気の両方で確認する。')
tbl([136,181,207],'''U3出力|三相コンバータ|2象限チョッパ3パラ
PA8 / PA9|CH1・2　U上 / U下|S1 / S4　1組目
PA10 / PA11|CH3・4　V上 / V下|S1 / S4　2組目
PB12 / PB13|CH5・6　W上 / W下|S1 / S4　3組目''')
p('16 MHz基準、HRTIM 160 MHz、上下カウント80 MHz。P=round(80 MHz / 2f) は1 kHzで40000、2 kHzで20000。三相のデッドタイムは50 ns × 2n、n=0～200。0設定を実機で許可するかはゲート側の仕様で決める。')
h('チョッパの理想波形　左端から1周期、上がS1、下がS4')
def waves():
 global y
 for j,duty in enumerate((.25,.5,.75)):
  x=36+178*j
  label(x,y,162,str(int(duty*100))+' %',10,navy,True)
  for row in (0,1):
   h0=y+27+row*17
   rect(x,h0,160,10,'E5ECEF')
   if row==0:
    for a in (0,1-duty/2):rect(x+160*a,h0,80*duty,10,teal)
   else:rect(x+80*(1-duty),h0,160*duty,10,navy)
  label(x,y+60,167,['両OFF区間あり','理想上は交互','両ON区間あり'][j],9,grey)
 y+=88
waves()
p('S2/S3はダイオード。チョッパでは相補デッドタイムを解除し、比較値kとP−kを使う。山谷で指令を一括反映する。0/100%、頂点付近の禁止領域、奇数Pでの50%と指令更新直後は別検証。')
tbl([117,407],'''実装|信号極性と選定理由
U23/U24 → U27|GATE=PWM AND RUN。HILSのPWM_Nはその反転。禁止時はH。
U25/U26|5 VのAHCTで3.3 V入力を受け、LIGHT=PWM AND OPT_EN。R32 10 kΩでOPT_ENをLにする。C40～44は対応するICに配置。''')
warn('2経路の遅延は異なる。実機モードのHILSは論理指令の観測で、実際の光量や受光結果は含まない。HILSモード中は光を禁止する。')
src('ST RM0440 §28.3.6・表237、ES0430 §2.11、TI SCLS237P §6、verification/mcu_timing.py。')

title('光送信 CH1～3　電流と極性','TEP518Bの並列スイッチ方式を継承。消灯時はドライバが電流を引き受けるため、停止中にも負荷がかかる。')
path('5 V → 合成63.46 Ω','LEDアノード','発光 または 分流','GND')
tbl([56,122,103,131,112],'''CH|ドライバ → 送信器|入力 1 kΩ|電流設定 4本|100 nF / 4.7 µF
1|U28 → U29|R33|R34～37|C45 / C46
2|U30 → U31|R38|R39～42|C47 / C48
3|U32 → U33|R43|R44～47|C49 / C50''')
h('SN75451BDR と HFBR-1522ETZ')
p('1・6番は1 kΩ経由で5 Vへ。2・7番にLIGHTを共通入力し、3・5番のオープンコレクタをアノードへ接続する。LIGHT=Hで両出力が開放され発光。Lで電流をGNDへ逃がして消灯する。2出力の均等分担は仮定しない。')
p('AHCT08の1出力がTTL入力2本を駆動。L時の吸込みは最大1.6 mA × 2 = 3.2 mA。8 mA時のVOL上限0.44 VでもVIL上限0.8 Vまで0.36 Vの余裕。電源正常時の静特性に限る。')
h('電流の一次見積り')
tbl([136,388],'''条件|計算と判断
TEPの110 Ω ∥ 150 Ω|220 Ωを2本、300 Ωを2本の並列にして同じ抵抗値で発熱を分散。
点灯時|（5 − 1.67）/ 63.46 ≈ 52.5 mA。VFは60 mA時の代表値を代用。
ばらつきの目安|4.75～5.25 V、VF 1.43～2.05 V、抵抗±1%で約42～61 mA。VFは電流に依存するので保証値ではない。LEDの直流絶対最大は80 mA。
消灯時|飽和電圧を0と置くと公称78.8 mA、上限側83.6 mA。抵抗電流でありLED電流ではない。''')
warn('実測する項目　消灯時の残光、両ドライバの電流と温度、最小パルスの光波形。SN75451Bの推奨動作範囲は4.75～5.25 V、0～70 ℃。カード全体の使用温度を別途確定する。')
src('TEP518B 2/2、TI SLRS021E §6・表8-1、SCLS237P §6、Broadcom AV02-3283EN pp.13–16。')

title('光送信 CH4～6　熱と光路の確認','6 CH共通の回路。抵抗の定格、送受信器間の光量、基板端の位置をそれぞれ確認してから実装へ進む。')
tbl([56,122,103,131,112],'''CH|ドライバ → 送信器|入力 1 kΩ|電流設定 4本|100 nF / 4.7 µF
4|U34 → U35|R48|R49～52|C51 / C52
5|U36 → U37|R53|R54～57|C53 / C54
6|U38 → U39|R58|R59～62|C55 / C56''')
h('停止中に集中する熱')
p('5.25 V、抵抗−1%、全消灯で220 Ωは最大5.25² / 217.8 ≈ 127 mW/本、300 Ωは93 mW/本。6 CHの抵抗だけで上限側約2.63 W。1206の定格低減、隣接部品と筐体内風量を含め温度を測る。ICの電源電流はこの値に含まない。TEPの別電源表記と異なり本案は5 V共通。')
h('光路損失の確認例')
p('仮に対向も同系列の対応品で、送信−13.9～−4 dBm、受光Lの範囲−24～−9.5 dBmの規定条件が揃えば、許容損失は下表となる。受光Hの条件は−43 dBm以下。')
tbl([113,193,218],'''確認する側|計算|不成立時の懸念
弱い送信器|−13.9 − (−24) = 10.1 dB以下|長距離・曲げ・劣化による断光判定
強い送信器|−4 − (−9.5) = 5.5 dB以上|短距離で規定入力範囲を超える''')
warn('送光仕様は60 mA条件。本案の電流、対向ゲートの型式、ファイバ種と長さが揃っていないので上記は採否に使えない。往路・復路ごとに損失と受光レベルを測る。')
h('U29～39の奇数番号とU40～45　部品面からの確認')
p('送信器3・4番はGND。両種類とも5・8番は機械固定専用の注記を優先し、独立ランドとした。図面上の端子配列は4・3・2・1、固定脚は5・8、開口側はローカル+Y。穴径1.0 mm、列間7.70 mm、固定脚から基板端までの1.9 mm寸法、前面板と抜差し空間を現物で照合する。')
src('TEP518B 2/2、Broadcom AV02-3283EN pp.4–5・13–18。表中のGroundと固定脚の個別注記は量産前にメーカーへ再確認。')

title('光応答 CH1～6　正常光の監視','ANS_BACKは正常時に常時発光。断光するとGOODが低下し、実機モードでは対応CHの異常を保持する。')
path('正常光 → VO=L','U46 → OPTOK=H','U9/10 → GOOD=H','異常保持を解除可')
tbl([96,129,299],'''入力|受信器 / C|U46を通った後の行先
CH1・2|U40・41 / C57・58|OPTOK1・2 → U9 → U11・12
CH3・4|U42・43 / C59・60|OPTOK3・4 → U9 → U13・14
CH5・6|U44・45 / C61・62|OPTOK5・6 → U10 → U15・16''')
h('HFBR受信器の端子とレベル変換')
p('1番VOと4番RLを接続し、内蔵プルアップを使用。2番GNDと3番5 Vの間に100 nFを各1個、配線長の合計を20 mm以内とする。内蔵抵抗は680～1700 Ω。5.25 V / 680 Ω = 7.72 mAで、8 mA時の出力仕様と照合した。')
p('TEPの2回路インバータを6回路のU46に集約。3.3 V駆動の74LVC14Aは入力5.5 Vまで許容し、ヒステリシスで緩い立上がりを整形する。C63は100 nF。')
tbl([112,220,192],'''条件|入力と判定|結果
受光中|VOL最大0.5 V、VT−最小0.8 V|静的余裕0.3 V、OPTOK=1
断光|VOがVT+を超える。3.6 V時の上限2.0 V|OPTOK=0、異常を保持
5 V低下|プルアップと受信器が仕様外|低レベルを正常と誤認し得る''')
warn('要改修　3.3 Vが生きたまま5 Vだけ落ちる場合、光出力の復電時に再点弧する懸念がある。電源監視でARM_ENを非同期解除し、安定後も再許可まで禁止する案を評価する。監視ICの追加だけでは5 V低下中の送光禁止は保証できない。')
p('断光遅延には受信器の応答、RLと配線容量の充電時間も含める。断光点とVO、OPTOK、RUN、実光を同時観測する。')
src('Broadcom AV02-3283EN pp.17–18、Nexperia 74LVC14A pp.6・8。閾値は3.0 / 3.6 V条件を参照。')

title('J4・J5　HILSの電気入出力','非絶縁、同一ラック内1～3 mを想定。FPGA側は負論理のPWMと正論理のRUNを区別する。')
tbl([130,90,190,114],'''J4 ピン番号|カードから|信号|終端位置
1～8 / 11～14|出力|PWM_N 1～4 / 5・6|FPGA側
15～16 / 17～18|出力|SYNC / RUN|FPGA側
21～28 / 31～34|入力|ANS 1～4 / 5・6|PWM側
35～36 / 37～38|入力|RX_RDY_N / RX_AUX|PWM側
9・10 / 19・20 / 29・30 / 39・40|共通|GND|両端を接続''')
p('差動対は奇数=P、偶数=N。J4はTSW-120-07-G-D、2列40極、2.54 mm。J5は1=RX_AUX、2=GND、3=SYNC、4=RUN、5=GNDの単端測定用。')
h('送信 U47・49 / 受信 U48・50')
p('DS90LV047Aの各出力は受端に100 Ωを1個。DS90LV048Aの入力は予備を含めR63～70の100 Ωを受信器側に置く。C64～67は各ICの100 nF。FPGA内蔵終端と外付けの二重実装を避ける。')
tbl([127,397],'''試験項目|観測する状態
実機モード|PWM_N=Lの間が点灯指令。RUN=Lで全出力H。HILS応答を変えても実機の判定に影響しない。
HILSモード|光を外す。READYとANSはLが正常。1 CHだけHにして、該当FLTと全PWM_N=Hを確認。復帰だけで再始動しないこと。
抜線・部分接触|受信器の開放時Hを利用。片線断、短絡、相手機器の電源断は開放と同等と仮定せず試験する。''')
warn('J4は逆挿し防止機構なし。相手ハウジング、ストレインリリーフ、4HP内の引出し方向は未確定。100 Ωツイストペアを用い、GND電位差を含めて受信側同相電圧の規定範囲と差動振幅を確認する。')
src('TI SNLS044D、SNLS045C §5・6・8.3.1。J4は試験専用。実機の光ファイバを外してからHILSへ切替。')

title('停止時間の見積りと試験計画','最遠端までの停止時間は未確定。A→B、B→Aの両方向で、故障を与えた瞬間から最後の有効光が消えるまでを測る。')
h('素子ごとの遅延を足した参考値　単位 ns')
tbl([144,291,89],'''区間|代表経路と加算値|小計
VO → 自カードのドライバ出力|U46、U9、U11、AND 7段、AHCT、SN75451B。6.4 + 5.2 + 5.9 + 7 × 4.1 + 9 + 25|80.2
VO → J1異常通知|上記の先頭3段、AND 4段、反転、LVDS。6.4 + 5.2 + 5.9 + 4 × 4.1 + 6.4 + 1.7|42.0
他カードJ1許可解除 → ドライバ出力|LVDS、反転、AND 3段、AHCT、ドライバ。2.7 + 6.4 + 3 × 4.1 + 9 + 25|55.4''')
p('各社の試験条件は異なる。特にSN75451Bは25 ℃、200 mAの試験値。ARM保持経路との競合、光応答と消灯、配線、両マスターの集約・伝送は未算入。自カードと遠隔の処理は並行する。3行の合計をシステムの保証値に使わない。')
h('試験手順　主回路から切り離し、光受信モニタを使用')
tbl([129,395],'''試験条件|合格条件と記録
電源・デバッガ|12 Vの緩慢な投入・遮断、各電源だけの低下、NRST、MCU停止。意図しない発光ゼロ。復電後の再ARM必須。突入、連続電流、最高温度も記録。
運転・設定|周波数両端、デッドタイム全201設定、指令の端点と更新境界を確認。実測した周波数・位相差・上下の休止時間を記録。設定通信中は出力禁止。
遮断・ラッチ|全スロットの各CHを順番に断光。複数同時、PERMIT解除、CPU停止下でも全72出力が停止し、復光のみでは再開しない。最初の異常とFLTを照合。
脱落・通信断|J3なし、HILS抜線、基準クロック停止、SPI停止、HEART固定。異常時の許可解除経路と期限を決定してから合否判定。''')
warn('未決事項　要求はµs単位。許容上限と測定閾値は未合意。断光、SLOT_OK_N、両マスターの許可、最遠端の受光を同一時間軸で記録し、電源・温度の両端で最大値を確認する。')
src('TI SNLS044D・045C、SCAS292S、SCES794G、SCLS237P、SLRS021E、Nexperia 74LVC14A・08A の動特性。')

title('参照資料と検証記録','青緑の資料名をクリックするとメーカーの公開資料を開く。確認箇所は各ページ下部、URLと取得ファイルのハッシュはverification/sources_rev05.csvに記録。')
import csv
rows=list(csv.reader(open(repo/'verification/sources_rev05.csv',encoding='utf-8-sig')))[1:]
assert len(rows)==21
for i,(desc,url,sha) in enumerate(rows[:-1]):
 if i in [0,7,9,16]:h({0:'STMicroelectronics　デバッガ、評価ボード、MCU',7:'コネクタと光部品',9:'Texas Instruments　伝送・論理・ドライバ',16:'論理閾値と電源'}[i])
 rect(36,y,524,17,'F0F5F7' if i%2 else 'F8FAFB')
 c.tag_begin(cairo.TAG_LINK,"uri='"+url+"' rect=[36 "+str(y)+" 524 17]")
 label(44,y+2,504,desc,9.3,teal,True)
 c.tag_end(cairo.TAG_LINK)
 y+=17
h('提供図と自動検査')
p('提供図「VME用PWM基板 TEP518B」2/2は光回路のみ参照。MCU、出力数、通信方式は本カード独自。評価ボードの回路と同一の動作を保証するものではない。')
p('ERC 0件。単独グローバルラベル、4方向交点、SPICE、フットプリントフィルタの4種は検査対象外。XMLの200部品・1002端子・182ネットを対象に接続を照合。応答選択65,536通りと許可・出力131,072通りの静的論理を検査した。過渡現象と故障率は対象外。')
src('verification/check.txt、review_logic.py、inventory_rev05.csv、SHA256SUMS。各社在庫は照会時点のみ。')
end()
s.finish()
