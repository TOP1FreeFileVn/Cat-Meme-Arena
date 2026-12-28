extends "res://drawing.gd"
## Non-interactive HUD layer. It has its own clock so spending again can retarget
## the count without replaying the entrance or interrupting the current sheet.
const Progress=preload("res://progression.gd")
const COUNT=.51
const TITLE_OUT=.07
const ENTER=.17
const HOLD=1.26
const FADE_END=1.49
const END=1.6
const COMBINE=.83
var pending=false
var initial=0
var target=0
var counting_from=0
var age=0.0
var since_gain=0.0
var training=false
var anchor=Vector2(195,84)
var span=1.0

func _ready():
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	z_index=20
	textures.ui_power=preload("res://art/ui_power.svg")
	hide()

func title_scale() -> float:
	if not visible or not training: return 1.0
	return 1.0-smoothstep(0,TITLE_OUT,age)+smoothstep(FADE_END,END,since_gain)

func displayed() -> int:
	var u=smoothstep(.06,COUNT,since_gain)
	return roundi(lerpf(counting_from,target,u))

func earn(before:int,after:int):
	if after<=before: return
	var continuing=target==before and (pending or (visible and since_gain<COMBINE))
	counting_from=displayed() if visible else (initial if continuing else before)
	if not continuing:
		initial=before
		counting_from=before
	if not visible:
		age=0.0
		pending=true
	elif since_gain>FADE_END:
		age=TITLE_OUT*(END-since_gain)/(END-FADE_END)
	elif since_gain>HOLD:
		# Reverse the fade without snapping back to full opacity.
		age=lerpf(ENTER,TITLE_OUT,(since_gain-HOLD)/(FADE_END-HOLD))
	target=after
	since_gain=0.0

func advance(dt:float,can_start:bool,on_training:bool,at:Vector2,scale_by:=1.0):
	if pending and can_start:
		training=on_training
		pending=false
		show()
	if not visible: return
	anchor=at
	span=scale_by
	if not can_start or since_gain+dt>=END:
		hide()
		return
	age+=dt
	since_gain+=dt
	self_modulate.a=smoothstep(TITLE_OUT,ENTER,age)*(1.0-smoothstep(HOLD,FADE_END,since_gain))
	queue_redraw()

func _strip(y:float,half:float,center:Color,edge:Color):
	# Feather both ends into the scene while keeping the digits opaque.
	var xs=[-195,-145,-65,65,145,195]
	var colors=[Color(edge,0),edge,center,center,edge,Color(edge,0)]
	for i in 5:
		var a=xs[i]
		var b=xs[i+1]
		draw_polygon([Vector2(a,y-half),Vector2(b,y-half),Vector2(b,y+half),Vector2(a,y+half)],
			[colors[i],colors[i+1],colors[i+1],colors[i]])

func _spark(at:Vector2,r:float,tint:Color):
	if r<.75 or tint.a<=.01: return
	var p=PackedVector2Array()
	for i in 8:
		p.append(at+Vector2.from_angle(i*PI/4)*Vector2(.78,1)*r*(.27 if i%2 else 1.0))
	draw_colored_polygon(p,tint)

func _arrow(at:Vector2):
	var points=PackedVector2Array([Vector2(-11,1),Vector2(0,-11),Vector2(11,1),
		Vector2(5,1),Vector2(5,10),Vector2(-5,10),Vector2(-5,1)])
	for i in points.size(): points[i]+=at
	points.append(points[0])
	draw_polyline(points,Color("172a1d"),4.5,true)
	points.resize(7)
	draw_colored_polygon(points,Color("89f957"))
	draw_polyline([at+Vector2(-5,-1),at+Vector2(0,-6),at+Vector2(5,-1)],Color("e7ff99"),2,true)

func _draw():
	viewport_setup()
	var fade=smoothstep(HOLD,FADE_END,since_gain)
	var enter=1.0-pow(1-clampf(age/.20,0,1),3)
	var hit=sin(PI*clampf((since_gain-.37)/.31,0,1))
	var pop=sin(PI*clampf(since_gain/.30,0,1))
	var at=anchor+Vector2(0,((1.0-enter)*12-fade*14)*span)
	basis=screen*Transform2D(0,Vector2(.84+.16*enter,.60+.40*enter)*span,0,at)
	draw_set_transform_matrix(basis)
	_strip(3,27,Color("201021ca"),Color("32182d60"))
	_strip(0,26,Color("3b1b2b"),Color("462335f9"))
	_strip(-13,12,Color("803821a2"),Color("703b472e"))
	for sign_y in [-1,1]:
		_strip(25*sign_y,1.6,Color("ffe693"),Color("ed862d"))
		_strip(22*sign_y,.65,Color("e48332"),Color("dc883266"))
		var shine=clampf((since_gain-.03)/.6,0,1)
		var x=lerpf(-152,152,shine)*sign_y
		var p=Vector2(x,25*sign_y)
		var alpha=sin(shine*PI)
		draw_colored_polygon([p-Vector2(42,0),p-Vector2(0,3),p+Vector2(42,0),p+Vector2(0,3)],Color(1,1,.8,alpha))
		_spark(p,9*alpha+.1,Color(1,1,.9,alpha))
	var flame=Vector2(-143,-1-pop*2)
	for i in 12:
		var v=Vector2.from_angle(i*TAU/12+.4*age)
		var tip=flame+v*(31+pop*8)
		draw_colored_polygon([flame+v.orthogonal()*7,tip,flame-v.orthogonal()*7],Color(1,.68,.13,.17+pop*.16))
	sprite("ui_power",flame,Vector2.ONE*(51+pop*7),-.08*pop)
	text_at("Lực chiến",Vector2(-72,0),17,PAPER,2,88)
	var total=Progress.format_power(displayed())
	var base=basis
	basis=base*Transform2D(0,Vector2.ONE*(1+hit*.12),0,Vector2(23,-hit*2))
	text_at(total,Vector2(0,2),29,Color("bb591d"),2,94)
	text_at(total,Vector2(0,-1),29,Color("ffdc55").lerp(WHITE,hit*.85),1,94)
	basis=base
	draw_set_transform_matrix(basis)
	_arrow(Vector2(96,-pop*6-2*sin(age*10)))
	var plus="+"+Progress.format_power(target-initial)
	text_at(plus,Vector2(135,2-pop*3),23,Color("2e9830"),2,55)
	text_at(plus,Vector2(135,-pop*3),23,Color("aeff68"),1,55)
	for i in 12:
		var t=clampf((since_gain-.035*(i%4))/.76,0,1)
		if t<=0 or t>=1: continue
		var x=([-150,-92,36,133][i%4])+sin(4.1*i)*(12+18*t)
		var y=(-1 if i%3 else 1)*(18+4*(i%3)+19*t)
		_spark(Vector2(x,y),(4+i%4)*sin(t*PI),Color(WHITE if i%2 else YELLOW,1.0-t*t))
