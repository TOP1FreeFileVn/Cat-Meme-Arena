extends RefCounted
## The desktop preview changes a snapshot only. Android uses the verified Play receipt.
const SKUS=["cat_bundle_starter","cat_bundle_gold","cat_bundle_diamond"]
const TITLE="Gói tân thủ"
const PRICE_VND=25000
const ITEMS=[
	["gems",300,"ui_gem","Kim cương","c4f2ff","155378"],
	["gold",10000,"ui_coin","Vàng","ffe296","824212"],
	["packs",3,"pack-mystery","Túi mèo bí ẩn","ecd8ff","623979"],
]
const TITLES=[TITLE,"Gói vàng","Gói kim cương"]
const PRICES=[PRICE_VND,49000,99000]
const AMOUNTS=[[ITEMS[0][1],ITEMS[1][1],ITEMS[2][1]],[400,60000,5],[1800,30000,9]]
const TONES=[Color("731933"),Color("843813"),Color("34246c")]
const BUNDLES=preload("res://art/shop_bundles.png")
const DURATION=.8
var selected:=0
var balances:Dictionary={}
var elapsed:=0.0
var quantity:=1
var includes_coat:=false

static func owns_calico(profile:Dictionary)->bool:
	var receipts=profile.get("play_receipts")
	return receipts is Dictionary and receipts.find_key(SKUS[0])!=null

func offers_coat(profile:Dictionary)->bool:
	return selected==0 and not owns_calico(profile)

func select(index:int):
	if index<0 or index>=TITLES.size(): return
	selected=index
	reset()

func reset():
	includes_coat=false
	balances.clear()
	quantity=1
	elapsed=0.0

func received(profile:Dictionary,count:int,new_coat:bool):
	reset()
	includes_coat=new_coat
	quantity=count
	for item in ITEMS: balances[item[0]]=profile[item[0]]

func previewing() -> bool:
	return not balances.is_empty()

func preview(profile:Dictionary):
	if previewing(): return
	includes_coat=offers_coat(profile)
	for i in ITEMS.size():
		var key=ITEMS[i][0]
		balances[key]=int(profile[key])+AMOUNTS[selected][i]

func advance(delta:float) -> bool:
	if not previewing() or elapsed>=DURATION: return false
	elapsed=minf(DURATION,elapsed+delta)
	return true

func _price(ui) -> String:
	if not ui.payments.preview: return ui.payments.label(SKUS[selected])
	return ui.Lang.money(PRICES[selected])+" ₫"

const BANNER=preload("res://art/starter_banner.png")
const TILE_COLORS=[Color("428dcc"),Color("df852d"),Color("9961cd")]

func _source(size:Vector2) -> Rect2:
	var tex=BANNER if selected==0 else BUNDLES
	var height=tex.get_height()*(1.0 if selected==0 else .5)
	var y=height*maxi(0,selected-1)
	var width=minf(tex.get_width(),(height-4)*size.x/size.y)
	return Rect2(tex.get_width(),y+2,-width,height-4)

func _tile(ui,i:int,c:Vector2,side:float,large:bool):
	var tile=Rect2(c-Vector2.ONE*side*.5,Vector2.ONE*side)
	if i==ITEMS.size():
		ui.box(tile,Color("ffe9bc"),9 if large else 6,ui.INK,2)
		ui.box(tile.grow(-4),Color("f99855"),5 if large else 3,ui.INK,0)
		ui.sprite("calico",c,Vector2.ONE*(side-9))
		return
	var item=ITEMS[i]
	ui.box(tile,Color(item[4]),9 if large else 6,ui.INK,2)
	ui.box(tile.grow(-4),TILE_COLORS[i],5 if large else 3,ui.INK,0)
	ui.sprite(item[2],c-Vector2(0,side*.07),Vector2.ONE*side*(.75 if i==2 else .70),-.10 if i==2 else 0)
	var amount=AMOUNTS[selected][i]
	var count=ui.Lang.gold(amount) if not large and item[0]=="gold" else ui.Lang.money(amount)
	ui.text_at(("+" if large else "×")+count,c+Vector2(0,side*.40),17 if large else 13,ui.WHITE,3,side-4)

func entry(ui,r:Rect2):
	var inside=r.grow(-3)
	ui._rounded_landscape(BANNER if selected==0 else BUNDLES,_source(inside.size),inside,15,false,3.0)
	var center=inside.end.x-94
	ui.text_at(TITLES[selected],Vector2(center,inside.position.y+17),20,Color("fff3ce"),3,173)
	var side=clampf(inside.size.y-72,46,52)
	var slots=ITEMS.size()+int(offers_coat(ui.profile))
	if slots==4: side=40
	for i in slots:
		_tile(ui,i,Vector2(center+(i-(slots-1)*.5)*(side+5),inside.get_center().y-3),side,false)
	# Follow the lower-right corner of the card and leave the gift visible.
	var h=roundf(inside.size.y*.235)
	var start=inside.end-Vector2(185,h)
	var strip=PackedVector2Array([start,Vector2(inside.end.x,start.y)])
	var corner=inside.end-Vector2.ONE*12
	for i in 11:
		strip.append(corner+Vector2.from_angle(i*PI/20)*12)
	strip.append(start+Vector2(-14,h))
	ui.surface.draw_colored_polygon(strip,TONES[selected])
	ui.surface.draw_polyline([strip[-1],start,strip[1]],TONES[selected].darkened(.25),2,true)
	ui.text_at(_price(ui),Vector2(center,inside.end.y-h*.5),18,ui.WHITE,3,167)
	for i in TITLES.size():
		ui.soft_disk(Vector2(start.x+12+i*10,inside.end.y-h*.5),3.2,ui.GOLD if i==selected else Color("ffffff70"))
	ui.card_target(r,"starter_offer",null,15)

func draw(ui):
	if previewing():
		var items={}
		for i in ITEMS.size(): items[ITEMS[i][2]]=AMOUNTS[selected][i]*quantity
		if includes_coat: items.calico=1
		ui.RewardStrip.draw(ui,items,elapsed,"back",ui.payments.preview)
		return
	var height=414
	var y=roundf((ui.page_height-height)*.5)
	var frame=ui._sheet(TITLES[selected],y,height,"","back",TONES[selected])
	var art=Rect2(frame.position.x,y+55,frame.size.x,112)
	var tex=BANNER if selected==0 else BUNDLES
	ui._rounded_landscape(tex,_source(art.size),art,1,false,0.0)
	ui.text_at(_price(ui),Vector2(287,y+110),25,ui.WHITE,3,160)
	var slots=ITEMS.size()+int(offers_coat(ui.profile))
	var step=336.0/slots
	for i in slots:
		var x=195+(i-(slots-1)*.5)*step
		_tile(ui,i,Vector2(x,y+229),70 if slots==4 else 78,true)
		ui.text_at(ITEMS[i][3] if i<ITEMS.size() else "Skin Pop Cat",Vector2(x,y+284),13,ui.INK,0,step-4)
	var r=Rect2(28,y+height-70,334,50)
	if ui.payments.preview:
		ui.text_at("Chỉ mô phỏng, số dư thật giữ nguyên",Vector2(195,y+height-91),14,Color("75442b"),0,332)
		ui.button(r,"Nhận thử","starter_preview",null,ui.ButtonTone.GOLD,18)
	else:
		ui.text_at("Google Play",Vector2(195,y+height-91),14,Color("75442b"),0,332)
		ui.payments.button(ui,r,SKUS[selected],"starter_buy",selected)
