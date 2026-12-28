extends RefCounted
## Adapted from Gear Meow's game/ui/CartonNav.gd. The lobby owns input,
## page transitions and sound, including when a second tap interrupts a slide.
const OUTLINE=Color("301e2b")
const LEFT_CLOSED := [Vector2(4,57),Vector2(50,57),Vector2(50,44),Vector2(23,44)]
const LEFT_OPEN := [Vector2(4,57),Vector2(-4,43),Vector2(17,32),Vector2(29,44)]
const DURATION=.285

# Each vector contains the expansion, lid angle and icon height.
var state:Array[Vector3]=[Vector3.ZERO,Vector3.ZERO,Vector3.ONE,Vector3.ZERO,Vector3.ZERO]
var previous:Array[Vector3]=[]
var selected=2
var elapsed=DURATION
var pressed=[0.,0.,0.,0.,0.]
var held=-1

func advance(dt):
	var dirty=false
	if elapsed<DURATION:
		elapsed=minf(DURATION,elapsed+dt)
		for i in state.size():
			var opening=i==selected
			var end=1.0 if opening else 0.0
			var start=previous[i]
			var weight=Tween.interpolate_value(start.x,end-start.x,minf(.24,elapsed),.24,Tween.TRANS_QUAD,Tween.EASE_IN_OUT)
			var lid=Tween.interpolate_value(start.y,end-start.y,minf(.15,elapsed),.15,Tween.TRANS_QUAD,Tween.EASE_OUT) if opening else Tween.interpolate_value(start.y,-start.y,clampf(elapsed-.06,0,.16),.16,Tween.TRANS_QUAD,Tween.EASE_IN_OUT)
			var lift=Tween.interpolate_value(start.z,1-start.z,clampf(elapsed-.065,0,.22),.22,Tween.TRANS_BACK,Tween.EASE_OUT) if opening else Tween.interpolate_value(start.z,-start.z,minf(.15,elapsed),.15,Tween.TRANS_QUAD,Tween.EASE_IN)
			state[i]=Vector3(weight,lid,lift)
		dirty=true
	for i in pressed.size():
		var target=1.0 if held==i else 0.0
		if pressed[i]!=target:
			pressed[i]=move_toward(pressed[i],target,dt/(.06 if held==i else .1))
			dirty=true
	return dirty

func paint(ui,index):
	if index!=selected:
		selected=index
		previous=state.duplicate()
		elapsed=0.0 if ui.slide else DURATION
		if elapsed==DURATION:
			for i in state.size(): state[i]=Vector3.ONE if i==selected else Vector3.ZERO
	var bottom=ui.page_height
	var base=ui.basis
	# A single dark rail leaves the bright lid silhouettes readable.
	var canvas=ui.backdrop
	ui.surface.draw_rect(Rect2(canvas.position.x,bottom-75,canvas.size.x,canvas.end.y-bottom+75),OUTLINE)
	ui.surface.draw_rect(Rect2(canvas.position.x,bottom-72,canvas.size.x,63),Color("573440"))
	ui.surface.draw_rect(Rect2(canvas.position.x,bottom-72,canvas.size.x,3),Color("87505a"))
	var total=5.0
	for cell in state: total+=.32*cell.x
	var x=5.0
	var rects=[]
	held=-1
	for i in state.size():
		var w=380*(1+.32*state[i].x)/total
		var hit=Rect2(x,bottom-75,w,75)
		rects.append(hit)
		if i==0: hit=hit.grow_side(SIDE_LEFT,5)
		if i==state.size()-1: hit=hit.grow_side(SIDE_RIGHT,5)
		if ui._pressed_at(hit,"shortcut",ui.NAV[i]): held=i
		ui.targets.append([hit,"shortcut",ui.NAV[i]])
		x+=w
	for i in state.size():
		if i!=selected: _cell(ui,base,i,rects[i])
	if selected>=0: _cell(ui,base,selected,rects[selected])
	ui.basis=base
	ui.surface.draw_set_transform_matrix(base)

func _cell(ui,base,i,rect):
	var lid=state[i].y
	var lift=state[i].z
	var press=pressed[i]
	var w=rect.size.x-2
	var pivot=Vector2(w*.5,70)
	var scale_by=1-.065*press
	var pos=Vector2(rect.position.x+1,rect.end.y-104+2*press)
	ui.basis=base*Transform2D(0,Vector2.ONE*scale_by,0,pos+pivot*(1-scale_by))
	ui.surface.draw_set_transform_matrix(ui.basis)
	var mid=w*.5
	var gold=ui.ACTION_COLORS[ui.ButtonTone.GOLD]
	var cream=ui.ACTION_COLORS[ui.ButtonTone.CREAM]
	# Limit the palette steps so repeated interrupted taps reuse cached styles.
	var warmth=roundf(lid*12)/12
	var fill=cream.pressed.lerp(gold.pressed,warmth) if press>.5 else Color("ffdfaa").lerp(gold.fill,warmth)
	var front=Rect2(1,55+7*lid,w-2,44-7*lid)
	var body=ui.basis
	ui.basis=body.translated_local(Vector2(0,7*lid))
	ui.surface.draw_set_transform_matrix(ui.basis)
	var inside=PackedVector2Array([Vector2(.04*w,57),Vector2(w*.24,44),Vector2(w*.76,44),Vector2(.96*w,57)])
	_quad(ui.surface,inside,Color("925031"))
	_outline(ui.surface,inside,false)
	for mirror in [false,true]: _draw_flap(ui,mirror,lid,w,fill)
	ui.basis=body
	ui.surface.draw_set_transform_matrix(body)
	# Draw the rising icon behind the front once it leaves its sticker position.
	var icon_at=Vector2(mid,lerpf(76,46,lift))
	var icon_size=Vector2.ONE*lerpf(34,41,lift)
	var behind=smoothstep(.04,.54,lift)
	if behind>0:
		ui.sprite(ui.ICONS[i],icon_at,icon_size)
	ui.box(front,cream.rim.lerp(gold.rim,warmth),6,OUTLINE,3,0,11)
	var face=front.grow(-3).grow_side(SIDE_BOTTOM,-4)
	ui.box(face,fill,3,OUTLINE,0,0,8)
	if press<.5:
		ui.surface.draw_rect(Rect2(face.position+Vector2(4,2),Vector2(7,2)),Color("fff6c9"))
	ui.box(front,Color.TRANSPARENT,6,OUTLINE,3,0,11)
	if lid<1:
		var tape=PackedVector2Array([Vector2(mid-4,45),Vector2(mid+4,45),Vector2(mid+6,57),Vector2(mid+6,63),Vector2(mid+3,61),Vector2(mid,63),Vector2(mid-3,61),Vector2(mid-6,63),Vector2(mid-6,57)])
		ui.local_at(Vector2(0,7*lid))
		var tint=Color(Color("fff1be"),1-lid)
		_quad(ui.surface,[tape[0],tape[1],tape[2],tape[8]],tint)
		_quad(ui.surface,[tape[8],tape[2],tape[2]+Vector2(0,4),tape[8]+Vector2(0,4)],tint)
		for j in [3,5,7]:
			_triangle(ui.surface,tape[j]+Vector2(0 if j==7 else -3,-2),tape[j]+Vector2(0 if j==3 else 3,-2),tape[j],tint)
		ui.surface.draw_rect(Rect2(mid-6,56.3,12,1.4),Color(Color("d08b4a"),1-lid))
		ui.surface.draw_set_transform_matrix(body)
	if behind<1:
		ui.sprite(ui.ICONS[i],icon_at,icon_size,0,Color(Color.WHITE,1-behind))
	if i==selected and lift>.45:
		ui.text_at(ui.NAV[i],Vector2(mid,78),14,Color(Color.WHITE,smoothstep(.45,.90,lift)),2,w-13)

func _flap_points(mirror: bool, phase: float, width: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in LEFT_CLOSED.size():
		var point: Vector2 = LEFT_CLOSED[i].lerp(LEFT_OPEN[i], phase)
		if mirror:
			point.x = 100.0 - point.x
		points.append(Vector2(point.x * width / 100.0, point.y))
	return points


# Canvas primitives share a batch. Unlike a dynamic polygon they don't allocate
# a separate mesh for every tiny lid edge on every frame of a tab switch.
static var empty_uv=PackedVector2Array()

func _quad(d:CanvasItem,points:PackedVector2Array,tint:Color):
	d.draw_primitive(points,PackedColorArray([tint,tint,tint,tint]),empty_uv)

func _triangle(d:CanvasItem,a:Vector2,b:Vector2,c:Vector2,tint:Color):
	d.draw_primitive([a,b,c],[tint,tint,tint],empty_uv)

func _line(d:CanvasItem,a:Vector2,b:Vector2,r:float,color:Color):
	var axis=(b-a).normalized()
	if axis==Vector2.ZERO: return
	var normal=axis.orthogonal()
	var side=normal*(r-.4)
	var fade=normal*(r+.4)
	var clear=Color(color,0)
	_quad(d,[a-side,b-side,b+side,a+side],color)
	for dir in [-1,1]:
		d.draw_primitive([a+dir*side,b+dir*side,b+dir*fade,a+dir*fade],[color,color,clear,clear],empty_uv)

func _outline(d:CanvasItem,p:PackedVector2Array,closed:bool):
	for i in (4 if closed else 3):
		var a=p[i]
		var b=p[(i+1)%4]
		var cap=(b-a).normalized()*.9
		_line(d,a-cap,b+cap,1.3,OUTLINE)

func _draw_flap(ui,mirror: bool, phase: float, width: float, fill: Color) -> void:
	var points := _flap_points(mirror, phase, width)
	# Two triangles remain valid as a projected flap turns through edge-on.
	for triangle in [PackedVector2Array([points[0], points[1], points[2]]), PackedVector2Array([points[0], points[2], points[3]])]:
		if absf((triangle[1] - triangle[0]).cross(triangle[2] - triangle[0])) > 0.01:
			_triangle(ui.surface,triangle[0],triangle[1],triangle[2],fill)
	_outline(ui.surface,points,true)
	var a=points[2].lerp(points[1],.22)
	var b=points[3].lerp(points[0],.22)
	_line(ui.surface,a.lerp(b,.14),a.lerp(b,.78),1.0,Color("ffedb6"))
