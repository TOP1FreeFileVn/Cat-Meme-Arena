extends RefCounted
## Player and resources on the top row, lobby shortcuts below the avatar.
const INK=Color("332937")
const PAPER=Color("fff6e6")
const FACE=Color("373345")
const PRESSED=Color("272533")
const BAR=Color("28364f")
const PILL_BG=Color("152036")
const PILL_PRESSED=Color("191420f5")
const POWER_TEXT=Color("ffda70")
const PLUS_FILL=Color("7cf052")
const AVATAR=Rect2(4,4,51,55)
const PLAYER_NAME=Rect2(55,4,92,26)
const POWER=Rect2(55,30,92,30)
const GEM_HIT=Rect2(149,3,77,42)
const GOLD_HIT=Rect2(228,3,77,42)
const ENERGY_HIT=Rect2(307,3,78,42)
const ICON_SIZE=28.0
const TEXT_INSET=ICON_SIZE+2
const END_INSET=5.0
const MENU=Rect2(6,65,46,35)
const SIDE_Y=139.0

static func _bar(ui):
	# Extend the background through the safe area; controls stay inside it.
	var left=minf(0,ui.backdrop.position.x)
	var top=minf(0,ui.backdrop.position.y)
	var width=maxf(390,ui.backdrop.end.x)-left
	for offset in [2,0]:
		var fill=BAR if offset==0 else INK
		ui.box(Rect2(left,top,width,44+offset-top),fill,0,INK,0)
		ui.box(Rect2(left-14,top,164-left,59+offset-top),fill,0,INK,0,0,14)

static func _profile(ui):
	var pressed=ui._pressed_at(AVATAR,"avatar",null) or ui._pressed_at(PLAYER_NAME,"avatar","name")
	var dy=2 if pressed else 0
	var name=ui.player_name()
	var cx=PLAYER_NAME.get_center().x
	while name.length()>1 and ui._label_metrics(name,15).x*.5>89:
		name=name.trim_suffix("…").left(name.trim_suffix("…").length()-1).strip_edges()+"…"
	ui.text_at(name,Vector2(cx,16+dy),16,Color.WHITE,0,89,INK,false)
	var power_y=43 if ui._pressed_at(POWER,"power",null) else 41
	var digits=ui._display_power_compact()
	var width=minf(62,ui._label_metrics(digits,roundi(19*1.09)).x*.5)
	ui.sprite("ui_power",Vector2(cx-width*.5-1,power_y),Vector2.ONE*24)
	ui.text_at(digits,Vector2(cx+13,power_y),19,POWER_TEXT,0,62,INK,false)
	var center=Vector2(28,29+dy)
	if ui.profile.avatar_frame:
		ui.Frames.portrait(ui,center+Vector2(0,1),46,ui.profile.avatar,ui.profile.avatar_frame,ui._owned_color(ui.profile.avatar))
	else:
		ui.box(Rect2(center-Vector2.ONE*23,Vector2.ONE*46),ui._owned_color(ui.profile.avatar),10,INK,0)
		ui.sprite(ui._avatar_art(ui.profile.avatar),center,Vector2.ONE*43)
	ui.targets.append([AVATAR,"avatar",null])
	ui.targets.append([PLAYER_NAME,"avatar","name"])
	ui.targets.append([POWER,"power",null])

static func _mini_plus(ui,at:Vector2):
	var cx=roundf(at.x)
	var cy=roundf(at.y)
	# Plump, chunky bright-green '+' with rounded arms matching Capybara Go.
	ui.box(Rect2(cx-6.4,cy-3.4,12.8,6.8),INK,3,INK,0)
	ui.box(Rect2(cx-3.4,cy-6.4,6.8,12.8),INK,3,INK,0)
	ui.box(Rect2(cx-4.7,cy-1.9,9.4,3.8),PLUS_FILL,1,INK,0)
	ui.box(Rect2(cx-1.9,cy-4.7,3.8,9.4),PLUS_FILL,1,INK,0)

static func _resource(ui,hit:Rect2,icon:String,txt:String,cmd:String,arg,txt_color:=PAPER):
	var down=ui._pressed_at(hit,cmd,arg)
	var dy=2 if down else 0
	# The bolt tapers to a point, so tuck the well under its wider middle.
	var is_energy=icon=="ui_energy"
	var inset=14 if is_energy else 8
	var pill=Rect2(hit.position.x+inset,10+dy,hit.size.x-inset,24)
	ui.box(pill,PILL_PRESSED if down else PILL_BG,8,INK,0)
	var cy=pill.get_center().y
	var icon_at=Vector2(hit.position.x+ICON_SIZE*.5,cy)
	ui.sprite(icon,icon_at,Vector2.ONE*(32.0 if is_energy else ICON_SIZE))
	_mini_plus(ui,icon_at+Vector2(8.5,8.5))
	var text_left=hit.position.x+TEXT_INSET
	var text_right=hit.end.x-END_INSET
	ui.text_at(txt,Vector2((text_left+text_right)*.5,cy),14,txt_color,0,text_right-text_left)
	ui.targets.append([hit,cmd,arg])
	return pill

static func _resources(ui):
	_resource(ui,GEM_HIT,"ui_gem",ui.Progress.compact_power(ui.profile.gems),"shortcut","Cửa hàng")
	_resource(ui,GOLD_HIT,"ui_coin",ui.Lang.gold(ui.profile.gold),"shortcut","Cửa hàng")
	var s=ui.Stamina.ensure(ui.profile)
	var low=s.value<ui.Stamina.STAGE_COST
	var epill=_resource(ui,ENERGY_HIT,"ui_energy","%d/%d"%[s.value,ui.Stamina.MAX],"shortcut",ui.Stamina.ENERGY_POPUP,Color("ff8c7a") if low else PAPER)
	if ui.Stamina.free_available(ui.profile,ui.profile.day):
		var badge=Vector2(epill.end.x-1,epill.position.y)
		ui.soft_disk(badge,5.2,INK)
		ui.soft_disk(badge,3.8,Color("ff5140"))

static func draw_gear(ui,center:Vector2,down:bool,radius:=16.0):
	var at=center+Vector2(0,2 if down else 0)
	var canvas=ui.surface
	canvas.draw_circle(at,radius+2.0,INK,true,-1,true)
	var fill=PRESSED if down else FACE
	canvas.draw_circle(at,radius,fill,true,-1,true)
	var sc=radius/18.0
	ui.local_at(at,.25 if down else 0.0,Vector2.ONE*sc)
	canvas.draw_colored_polygon(ui.gear_shape,PAPER)
	canvas.draw_circle(Vector2.ZERO,4.8,fill,true,-1,true)
	canvas.draw_set_transform_matrix(ui.basis)

static func _chapter(ui,lg:int,center_y:float):
	var hit=Rect2(85,center_y-33,220,66)
	var down=ui._pressed_at(hit,"shortcut","Chương")
	var mid=hit.get_center()+Vector2(0,2 if down else 0)
	var ch=ui.CHAPTERS[lg]
	var done=clampi(ui.profile.won-ch.start,0,ch.size)
	var subtitle="Đã vượt %d/%d màn"%[done,ch.size]
	if lg==0: subtitle="Chặng %d  ·  %s"%[ui.Alley.stop(done)+1,ui.Alley.place(done)]
	var title="%d. %s"%[lg+1,ui.Lang.localize(ch.title)]
	ui.text_at(title,mid-Vector2(0,10),25,PAPER,3,209)
	ui.text_at(subtitle,mid+Vector2(0,15),15,PAPER,2,209)
	ui.targets.append([hit,"shortcut","Chương"])

static func paint(ui,lg:int,road_top:float):
	_chapter(ui,lg,roundf(road_top*.48))
	_bar(ui)
	_profile(ui)
	_resources(ui)
	var down=ui._pressed_at(MENU,"shortcut","Menu")
	var at=MENU.get_center()+Vector2(0,2 if down else 0)
	ui.box(Rect2(at-Vector2(18,15),Vector2(36,30)),PRESSED if down else FACE,10,INK,2)
	for i in [-1,0,1]:
		ui.box(Rect2(at+Vector2(-10,7*i-2),Vector2(20,4)),PAPER,2,INK,0)
	if ui.profile.meow_mail==1 or ui.friends.alert:
		ui.soft_disk(at+Vector2(17,-14),7,INK)
		ui.soft_disk(at+Vector2(17,-14),5,Color("ff5140"))
	ui.targets.append([MENU,"shortcut","Menu"])
	ui._shortcut(ui.Events.HUB,42,SIDE_Y)
	ui._shortcut("Nhiệm vụ",42,SIDE_Y+79)
	ui._shortcut(ui.Stamina.TITLE,348,SIDE_Y)
