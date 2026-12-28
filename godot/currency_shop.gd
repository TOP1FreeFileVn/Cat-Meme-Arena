extends RefCounted

const SHEET="currency_shop"
const STEP=199
const NEXT_ROW=156
const GEM_HEIGHT=STEP+NEXT_ROW
const BUNDLES=preload("res://art/currency_bundles.png")
const GEM_CART=preload("res://art/currency_cart.png")
# [amount, cost]. Gold costs gems, gem prices are preview-only VND.
const OFFERS=[
	[3000,30],[15000,135],[36000,300],
	[200,22000],[500,44000],[1100,89000],
	[2500,179000],[6600,449000],[14000,899000],
]
var selected:=-1
var age:=-1.0
var quantity:=1

static func sku(id:int)->String:
	return "cat_gems_%d"%OFFERS[id][0]

func select_offer(ui,id):
	if ui.tab!="Cửa hàng" or ui.popup or not id is int or id<0 or id>=OFFERS.size(): return
	if id>=3 and not ui.payments.visible: return
	selected=id
	quantity=1
	age=-1
	ui.popup=SHEET
	var event={"item_name":"gold" if id<3 else "gems","quantity":OFFERS[id][0]}
	if id<3: event.cost=OFFERS[id][1]
	ui._track("currency_offer",event)

func confirm(ui,id):
	if ui.tab!="Cửa hàng" or ui.popup!=SHEET or id!=selected or age>=0 or ui.sheet_age<ui.ARRIVE: return
	if selected<0 or selected>=OFFERS.size(): return
	var amount=OFFERS[selected][0]
	var price=OFFERS[selected][1]
	if selected>=3:
		if not ui.payments.preview:
			ui.payments.buy(ui,sku(selected))
			return
	else:
		if ui.profile.gems<price: return
		ui.profile.gems-=price
		ui.profile.gold+=amount
		if not ui._save():
			ui.profile.gems+=price
			ui.profile.gold-=amount
			ui.notice("Chưa lưu được quà. Thử lại nhé.")
			return
		ui._currency("gems",-price,"gold_exchange")
		ui._currency("gold",amount,"gold_exchange")
	age=0
	ui.targets.clear()

func _bundle(ui,id:int,center:Vector2,scale_by:=.8):
	var src=Rect2(128*(id%3),96*floori(id/3.0),128,96)
	var size=src.size*scale_by
	ui.surface.draw_texture_rect_region(BUNDLES,Rect2(center-size*.5,size),src)

func pile(ui,id:int,center:Vector2):
	match id:
		3:
			ui.sprite("ui_gem",center,Vector2.ONE*49)
		4:
			_bundle(ui,3,center,.66)
		5:
			ui.sprite("ui_gem",center+Vector2(0,-13),Vector2.ONE*39)
			for side in [-1,1]:
				ui.sprite("ui_gem",center+Vector2(side*23,-4),Vector2.ONE*35,side*.24)
			_bundle(ui,3,center+Vector2(0,9),.74)
		6:
			_bundle(ui,4,center)
		7:
			ui.surface.draw_texture_rect(GEM_CART,Rect2(center-Vector2(39,30.5),Vector2(78,61)),false)
		8:
			for side in [-1,1]:
				ui.sprite("ui_gem",center+Vector2(side*33,12),Vector2.ONE*32,side*.32)
			_bundle(ui,5,center)
		_:
			_bundle(ui,id,center)

func row(ui,top:float,gems:bool):
	if not ui._row_visible(top-16,GEM_HEIGHT if gems else STEP): return
	var label=ui.Lang.localize("Kim cương" if gems else "Vàng")
	var span=minf(178,ui._label_metrics(label,18).x*.5)
	ui.text_at(label,Vector2(15+span*.5,top),18,ui.WHITE,2,span)
	ui.surface.draw_line(Vector2(26+span,top),Vector2(273 if gems else 374,top),Color("ffdfae99"),2,true)
	if gems:
		ui.text_at("Nhận thử" if ui.payments.preview else "Google Play",Vector2(326,top),14,ui.PAPER,2,94)
	for id in (range(3,OFFERS.size()) if gems else range(3)):
		var r=Rect2(12+(id%3)*125,top+22+(NEXT_ROW if id>=6 else 0),116,147)
		var x=r.get_center().x
		var y=r.position.y
		var down=ui._pressed_at(r,"currency_offer",id)
		var band=Color("3279ac") if gems else Color("cd742a")
		ui.box(r,Color("94cee9") if gems else Color("ffcf73"),13,ui.INK,0)
		ui.box(Rect2(x-58,y,116,31),band,13,ui.INK,0,0,0)
		var art=Rect2(x-55,y+31,110,71)
		ui.surface.draw_texture_rect(ui.DUEL_LIGHT,art,false,Color("a5f4ff") if gems else Color("fff1aa"))
		pile(ui,id,Vector2(x,y+66))
		ui.box(r,Color.TRANSPARENT,13,ui.INK,3)
		ui.text_at(ui.Lang.money(OFFERS[id][0]),Vector2(x,y+17),18,ui.WHITE,2,103)
		var tone=ui.ButtonTone.LIME
		if gems and not ui.payments.preview and not ui.payments.available(sku(id)): tone=ui.ButtonTone.DISABLED
		var tag=ui.shop_face(Rect2(x-50,y+102,100,38),down,tone,false)
		if gems:
			var label_price=ui.Lang.money(OFFERS[id][1])+" ₫" if ui.payments.preview else ui.payments.label(sku(id))
			ui.action_label(label_price,tag,15,tone,92)
		else: ui._gem_price(tag,OFFERS[id][1],23,16,2,tone)
		ui.targets.append([r,"currency_offer",id])

func draw(ui):
	var gems=selected>=3
	var amount=OFFERS[selected][0]
	var price=OFFERS[selected][1]
	if age>=0:
		var rewards={}
		rewards["ui_gem" if gems else "ui_coin"]=amount*quantity
		ui.RewardStrip.draw(ui,rewards,age,"back",gems and ui.payments.preview)
		return
	var y=roundf(ui.page_height*.5-151)
	ui._sheet("Kim cương" if gems else "Vàng",y,302,"","back",Color("245777") if gems else Color("915023"))
	pile(ui,selected,Vector2(195,y+101))
	ui.text_at("+"+ui.Lang.money(amount),Vector2(195,y+149),23,ui.INK,0,310)
	var enough=ui.profile.gems>=price
	if gems and not ui.payments.preview:
		ui.text_at("Google Play",Vector2(195,y+192),15,ui.INK,0,318)
	elif gems:
		ui.text_at(ui.Lang.localize("Giá dự kiến %s · Không thu tiền")%(ui.Lang.money(price)+" ₫"),Vector2(195,y+192),15,ui.INK,0,318)
	else:
		ui.sprite("ui_gem",Vector2(93,y+184),Vector2.ONE*28)
		ui.text_at(ui.Lang.money(ui.profile.gems),Vector2(149,y+184),16,ui.INK,0,78)
		ui.text_at("→" if enough else "/",Vector2(201,y+184),20)
		ui.text_at(ui.Lang.money(ui.profile.gems-price if enough else price),Vector2(263,y+184),16,Color("20704b") if enough else ui.INK,0,95)
		if not enough: ui.text_at(ui.Lang.localize("Thiếu %d kim cương")%(price-ui.profile.gems),Vector2(195,y+212),14,Color("af3229"),0,289)
	var r=Rect2(38,y+230,314,51)
	if gems and not ui.payments.preview: ui.payments.button(ui,r,sku(selected),"currency_confirm",selected)
	elif gems: ui.button(r,"Nhận thử","currency_confirm",selected,ui.ButtonTone.GREEN,18)
	elif not enough: ui.button(r,"Mua","",null,ui.ButtonTone.DISABLED,18)
	else:
		var at=ui.button(r,"","currency_confirm",selected,ui.ButtonTone.GREEN,18)
		ui.action_label("Mua",at-Vector2(46,0),18,ui.ButtonTone.GREEN,88)
		ui._gem_price(at+Vector2(43,0),price,25,18,2,ui.ButtonTone.GREEN)
