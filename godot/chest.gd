extends RefCounted
## Only presents a committed reward. Taps, payment and saving belong to the lobby.
const NAME="Rương mèo"
const QUICK="Mở hộp mèo"
const LID=preload("res://art/chest_inside.svg")
const TAB=preload("res://art/chest_tab.svg")
const ROLL=preload("res://art/chest_roll.svg")
const LIGHT=preload("res://art/duel_light.tres")
const PEEL_AT=.23
const PRIZE_AT=.74
const END=1.15
const STARS=[Vector2(-128,-48),Vector2(105,-73),Vector2(139,21),Vector2(-114,43),Vector2(112,72),Vector2(-148,2)]
var day_three=false
var age=-1.0
var clock=0.0

func reset(daily:=false):
	day_three=daily
	age=-1.0
	clock=0.0

func open():
	age=0.0

func advance(delta:float) -> bool:
	var previous=floori(clock*30)
	clock+=delta
	if age<0 or age>=END: return floori(clock*30)!=previous
	age=minf(END,age+delta)
	return true

func _spark(canvas,at:Vector2,r:float,color:Color):
	if r<.75: return
	var points=PackedVector2Array()
	for i in 8:
		points.append(at+Vector2.from_angle(i*PI/4)*Vector2(.78,1)*r*(1.0 if i%2==0 else .34))
	canvas.draw_colored_polygon(points,color)

func _light(c,at:Vector2,size:Vector2,color:Color):
	c.draw_texture_rect(LIGHT,Rect2(at-size*.5,size),false,color)

# Peel the ellipse from the right edge. The roll follows the cut, with the
# pull tab attached behind it. All parts use the icon's 300 x 300 coordinates.
func _peel(ui,tex,t:float):
	var c=ui.surface
	var pull=smoothstep(.02,.19,t)
	var peel=smoothstep(.23,.47,t)
	# Reuse the painted lower half of the inventory icon, hiding its fixed pull tab.
	var body=Rect2(0,120,300,180)
	c.draw_texture_rect_region(tex,body,Rect2(body.position*tex.get_size()/300,body.size*tex.get_size()/300))
	c.draw_texture_rect(LID,Rect2(0,0,300,300),false)
	if peel>.012:
		var half=acos(1.0-2.0*peel)
		var cut=PackedVector2Array()
		for i in 41:
			cut.append(Vector2(150,111)+Vector2.from_angle(half*(i*.05-1))*Vector2(106,29))
		c.draw_colored_polygon(cut,Color("9e4829").lerp(Color("ffc448"),peel))
		_light(c,Vector2(249-90*peel,113),Vector2(167*peel,53*peel),Color("fff495"))
	var release=sin(PI*smoothstep(.43,.70,t))
	var joint=Vector2(154,117)+Vector2(53*pull-104*peel,-7*pull-35*peel-9*release)
	ui.local_at(joint,-.24*pull-.47*peel+.075*release,Vector2.ONE*(1-.14*peel))
	c.draw_texture_rect(TAB,Rect2(-53,-88,112,104),false)
	c.draw_set_transform_matrix(ui.basis)
	if peel>.012:
		var width=sqrt(peel)
		var fold=Vector2(217-126*peel,114-16*peel-6*release)
		ui.local_at(fold,-.29*(1-peel)+.08*release,Vector2(1.12*width,width+.09*release))
		c.draw_texture_rect(ROLL,Rect2(-80,-71,156,116),false)
		c.draw_set_transform_matrix(ui.basis)
	if peel>.62:
		var lit=smoothstep(.62,1,peel)
		_light(c,Vector2(169,103),Vector2(182,91)*lit,Color(1,.73,.12,.48))
		for glint in [Vector2(139,99),Vector2(208,112)]:
			var radius=(19 if glint.x<150 else 12)*lit
			_spark(c,glint,radius*1.33,Color("d17a12"))
			_spark(c,glint,radius,Color("fffad7"))

func _tin(ui,at:Vector2,down:bool) -> Vector2:
	var c=ui.surface
	var t=maxf(0,age)
	var release=smoothstep(.44,.84,t)
	var hop=sin(PI*smoothstep(.23,.56,t))
	var press=.09*int(down)+.13*smoothstep(0,.15,t)*(1-smoothstep(.22,.31,t))-.08*hop+.09*sin(PI*smoothstep(.56,.73,t))
	var tilt=.075*sin(TAU*smoothstep(.01,.38,t))-.05*hop
	var phase=fposmod(clock+.14,1.56)
	var shake=sin(phase*32)*sin(PI*minf(phase/.57,1.0))
	var idle=1-smoothstep(0,.13,t)
	tilt+=idle*(shake*.088+sin(clock*3.2)*.014)
	press+=idle*(.024*sin(clock*4.7)+.035*absf(shake))
	var z=lerpf(.94,.36,release)
	var foot=at+Vector2(0,112+54*release)
	var size=Vector2(1+press*.5,1-press)*z
	_light(c,foot+Vector2(0,2),Vector2(319-45*hop,34)*z,Color("081a39ba"))
	var saved=ui.basis
	var base=foot-Vector2(0,29*hop+idle*(6*absf(shake)+3*sin(clock*4.7)))
	var transform=Transform2D(tilt,size,0,base)*Transform2D(0,Vector2(-150,-272))
	ui.basis=saved*transform
	c.draw_set_transform_matrix(ui.basis)
	var tex=ui.textures.ui_map_chest
	if t==0.0:
		c.draw_texture_rect(tex,Rect2(0,0,300,300),false)
	else:
		_peel(ui,tex,t)
	ui.basis=saved
	c.draw_set_transform_matrix(saved)
	return transform*Vector2(162,107)

func _burst(ui,origin:Vector2):
	var c=ui.surface
	var flash=smoothstep(.32,.46,age)*(1-smoothstep(.47,.69,age))
	if flash>0:
		_light(c,origin-Vector2(0,18),Vector2(253,150),Color(1,.73,.10,.81*flash))
		_light(c,origin,Vector2(162,40),Color(1,1,.89,flash))
	if age<.36 or age>=END: return
	for i in 21:
		var p=clampf((age-.36-(i%3)*.034)/.69,0,1)
		var direction=Vector2.from_angle(-PI*.5+sin(i*2.4)*1.67)
		var offset=direction*(95+7*(i%10))*(1-pow(1-p,3))+Vector2(0,99*p*p)
		var radius=(5+i%7)*sin(PI*sqrt(p))
		var point=Vector2(195,ui.page_height*.5-34)+offset
		ui.local_at(point,p*2.3+i)
		_spark(c,Vector2.ZERO,radius,ui.YELLOW)
		_spark(c,Vector2.ZERO,radius*.62,ui.WHITE)
		c.draw_set_transform_matrix(ui.basis)

func draw(ui,task_count:=0):
	var ready=age<0
	var done=age>=(1.08 if day_three else .97)
	var at=Vector2(195,ui.page_height*.5-18)
	var c=ui.surface
	var hit=Rect2(0,0,390,ui.page_height)
	ui.sheet_rect=hit
	ui.basis=ui.screen
	c.draw_set_transform_matrix(ui.basis)
	c.draw_rect(hit.grow(500),Color("100d2bc9"))
	var lit=smoothstep(.34,.46,age)
	var light_center=at-Vector2(0,55*smoothstep(.43,.77,age))
	var glow=Color("3499c6").lerp(Color("ffa52e"),lit)
	_light(c,light_center,Vector2.ONE*(530+20*sin(clock*3)),Color(glow,.64))
	for i in 13:
		var a=clock*.19+i*TAU/13
		var r=230+22*sin(i+clock*1.8)
		var vertices=PackedVector2Array([light_center,light_center+Vector2.from_angle(a)*r,light_center+Vector2.from_angle(a+.21)*r])
		c.draw_polygon(vertices,PackedColorArray([Color(glow,.48),Color.TRANSPARENT,Color.TRANSPARENT]))
	for i in 12:
		var phase=clock*2.1+i*2.4
		var p=STARS[i%6]*Vector2(1.04,1.40)
		if i>=6: p=Vector2(p.y,-p.x)*1.14
		if p.y>135: p.x+=108 if p.x>=0 else -108
		var pulse=pow(.5+.5*sin(phase),2)
		ui.local_at(at+p+Vector2(cos(phase)*5,sin(phase*.63)*9),.28*sin(phase))
		_spark(c,Vector2.ZERO,2+8*pulse,Color("ffe487") if i%3 else ui.WHITE)
		c.draw_set_transform_matrix(ui.basis)
	var down=ready and ui._pressed_at(hit,"open_chest",null)
	if ready: ui.targets.append([hit,"open_chest",null])
	var origin=_tin(ui,at,down)
	_burst(ui,origin)
	if task_count>0:
		ui.targets.clear()
		if age>=PRIZE_AT:
			ui.RewardStrip.draw(ui,ui.task_receipt,age-PRIZE_AT,"dismiss_reward" if done else "")
		else:
			ui.text_at(ui.Lang.localize(NAME)+" ×"+str(task_count),at-Vector2(0,180),23,ui.PAPER,3,320)
		return
	if age>=PRIZE_AT:
		var items={"pack-mystery":1}
		if day_three: items={"ui_coin":ui.DAILY[2],"ui_gem":ui.DAILY_GEMS,"pack-mystery":1}
		ui.RewardStrip.draw(ui,items,age-PRIZE_AT,"back" if done else "")
		return
	if ready:
		var pulse=.5+.5*sin(clock*4.7)
		ui.text_at("Chạm để mở",at+Vector2(0,185+3*pulse),23,Color(ui.PAPER,.77+.23*pulse),2)
