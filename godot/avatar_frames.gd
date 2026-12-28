extends RefCounted

# Stable IDs stored with the portrait. Zero preserves the original unframed avatar.
const TITLES=["Không khung","Đồng","Bạc","Vàng","Bạch kim","Kim cương","Cao thủ","Tháp mèo"]
const ATLAS=preload("res://art/profile_rims.png")
# Bounds and optical portrait centers in the original transparent atlas.
const REGIONS=[
	Rect2(),Rect2(40,25,382,399),Rect2(479,24,378,399),Rect2(915,25,380,415),
	Rect2(1339,57,405,381),Rect2(29,439,406,425),Rect2(460,430,410,434),Rect2(896,448,417,414)]
const CENTERS=[Vector2.ZERO,Vector2(231,247),Vector2(668,247),Vector2(1103,242),
	Vector2(1541,242),Vector2(231,680),Vector2(665,681),Vector2(1104,690)]
const INK=Color("301e2b")
const Ladder=preload("res://ladder.gd")

static func unlocked(p,id)->bool:
	if not id is int or id<0 or id>=TITLES.size(): return false
	if id==0: return true
	if id==7: return p.tower_cleared>=10
	if id==1: return p.ladder.wins>0 or p.ladder.best>=Ladder.WIN
	return Ladder.tier(p.ladder.best)>=id-1

static func requirement(id:int)->String:
	if id==1: return "Thắng 1 trận xếp hạng"
	if id==7: return "Vượt tầng 10 Tháp mèo"
	return "Đạt hạng "+TITLES[id]


static func portrait(ui,at:Vector2,side:float,cat:int,frame:int,fill:Color):
	if frame<=0 or frame>=TITLES.size():
		ui.box(Rect2(at-Vector2.ONE*side*.5,Vector2.ONE*side),fill,roundi(side*.21),INK,2)
		ui.sprite(ui._avatar_art(cat),at,Vector2.ONE*side*.9)
		return
	var region=REGIONS[frame]
	var scale=side/393.0
	var center=at+(CENTERS[frame]-region.get_center())*scale
	var pad=Vector2(275,258)*scale
	ui.box(Rect2(center-pad*.5,pad),fill,roundi(side*.12),INK,0)
	ui.sprite(ui._avatar_art(cat),center,Vector2.ONE*(side*.60))
	var size=region.size*scale
	ui.surface.draw_texture_rect_region(ATLAS,Rect2(at-size*.5,size),region)

static func picker(ui,y:float):
	var p=ui.profile
	var id=ui.frame_preview
	var fill=ui._owned_color(p.avatar)
	var owned=unlocked(p,id)
	var active=p.avatar_frame==id
	ui.box(Rect2(30,y+177,330,111),Color("244e64"),14,INK,2)
	portrait(ui,Vector2(90,y+233),88,p.avatar,id,fill)
	ui.text_at(TITLES[id],Vector2(244,y+214),21,Color("ffdb76"),2,199)
	var note="Đang dùng" if active else ("Đã mở" if owned else requirement(id))
	ui.text_at(note,Vector2(244,y+250),14,ui.WHITE,1,205)
	for i in TITLES.size():
		var tile=Rect2(30+85*(i%4),y+303+85*floori(i/4.0),75,75)
		var available=unlocked(p,i)
		if i==id: ui.box(tile,Color("ffcf58"),13,INK,2)
		portrait(ui,tile.get_center(),61 if i else 52,p.avatar,i,fill)
		if i==p.avatar_frame: ui.check_badge(tile.end-Vector2(11,11))
		elif not available: ui.sprite("ui_map_lock",tile.end-Vector2(12,12),Vector2.ONE*20)
		ui.card_target(tile,"preview_frame",i,12)
	var label="Đang dùng" if active else ("Chưa mở" if not owned else ("Tháo khung" if id==0 else "Dùng khung"))
	var enabled=owned and not active
	ui.button(Rect2(30,y+478,330,47),label,"equip_frame" if enabled else "",id,ui.ButtonTone.GREEN if enabled else ui.ButtonTone.DISABLED,17)
