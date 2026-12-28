extends RefCounted
## Lobby illustration only. Stamina owns the clock and all reward rolls.
const Header=preload("res://lobby_header.gd")
const PERIOD=4.8
const FOOT=87.0
const SAND=["e4ce9a","efd297","d39888","e2cb91","e8d8b7"]
# Blend matching tree trunks or pillars. Each landmark appears once per strip.
const EDGES=[Vector2(55,962),Vector2(66,985),Vector2(15,1007),Vector2(47,960),Vector2(86,935)]
const RIVALS=[["rival_grump","rival_spot"],["rival_fox","rival_yell"],["rival_ghost","rival_fluff"],["rival_hunt","rival_grump"],["rival_ghost","rival_fox"]]
var flights:Array=[]

func collect(reward:Dictionary,origin:Vector2,t:float):
	# Shards converted to gold on a maxed roster must not fly to the avatar.
	var count=0
	for amount in reward.grants.values(): count+=amount
	flights.append({"start":t,"at":origin,"gold":reward.gold>0,"pieces":mini(3,count),"bonus":reward.jackpot})
	if flights.size()>4: flights.pop_front()

static func _sky(ui,lg:int,travel:float):
	const WIDTH=366.0
	const SEAM=6.0
	var band=ui.HORIZONS[lg]
	var edges=EDGES[lg]
	var sx=(edges.y-edges.x)/WIDTH
	var height=minf(247,band.y-band.x)
	var offset=fposmod(travel*32.0+16.0,WIDTH)
	var join=WIDTH-offset
	var w=minf(340,join)
	var top=band.y-height
	ui.surface.draw_texture_rect_region(ui.WORLDS,Rect2(0,0,w,71),Rect2(edges.x+offset*sx,top,w*sx,height))
	if join<340:
		ui.surface.draw_texture_rect_region(ui.WORLDS,Rect2(join,0,340-join,71),Rect2(edges.x,top,(340-join)*sx,height))
	if join<340+SEAM:
		var a=maxf(0,join-SEAM)
		var b=minf(340,join)
		var uv=PackedVector2Array()
		var pts=PackedVector2Array([Vector2(a,0),Vector2(b,0),Vector2(b,71),Vector2(a,71)])
		var colors=PackedColorArray()
		for p in pts:
			uv.append(Vector2(edges.x+(p.x-join)*sx,top+p.y*height/71)/ui.WORLDS.get_size())
			colors.append(Color(1,1,1,1-(join-p.x)/SEAM))
		ui.surface.draw_polygon(pts,colors,uv,ui.WORLDS)
	# Match the top corners of the outer stroke without a separate viewport.
	for side in [0,340]:
		ui.local_at(Vector2(side,0),0,Vector2(1 if side==0 else -1,1))
		ui.surface.draw_colored_polygon([Vector2.ZERO,Vector2(14,0),Vector2(8,1.5),Vector2(4,4),Vector2(1.5,8),Vector2(0,14)],ui.PAPER)
	ui.surface.draw_set_transform_matrix(ui.basis)

static func _landscape(ui,lg:int,travel:float):
	_sky(ui,lg,travel)
	ui.box(Rect2(0,70,340,34),Color(SAND[lg]),0,ui.INK,0,0,14)
	ui.surface.draw_rect(Rect2(0,69,340,2),Color("654436"))
	ui.surface.draw_rect(Rect2(0,71,340,2),Color("75442730"))
	for i in 14:
		var px=wrapf(i*43-travel*(86 if i%2 else 121),9,331)
		var py=76+(i*7)%21
		ui.local_at(Vector2(px,py),0,Vector2(1,.38))
		ui.soft_disk(Vector2.ZERO,2.7+i%3,Color("78492935"))
	ui.surface.draw_set_transform_matrix(ui.basis)

static func _shadow(ui,x:float,r:float):
	ui.local_at(Vector2(x,FOOT),0,Vector2(1,.2))
	ui.soft_disk(Vector2.ZERO,r,Color("61352558"))
	ui.surface.draw_set_transform_matrix(ui.basis)

static func _runner(ui,t:float,travel:float,hit:float,running:bool):
	var id=ui._fighter_skin(ui.profile.fighter)
	var actor=ui._player_art(id)
	var custom=ui.profile.fighter==ui.CUSTOM
	var size_px=minf(62.0 if custom and ui.profile.acc else 72.0,57.0*ui.cat_scale(id))
	var phase=travel*PI/.36
	var stride=sin(phase)
	var wind=smoothstep(-.36,-.17,hit)*(1.0-smoothstep(-.17,-.04,hit))
	var strike=smoothstep(-.16,0,hit)*(1.0-smoothstep(.09,.52,hit))
	var run=(1.0-wind)*(1.0-strike) if running else 0.0
	var x=137+5*sin(t*TAU/PERIOD)-11*wind+46*strike
	var hop=absf(stride)*run
	var lift=6*hop+3*strike
	var squash=.055*hop-.13*wind-.07*strike+.016*sin(phase*.5 if running else t*3.2)
	_shadow(ui,x,size_px*.38-lift*.48)
	for i in 3:
		var age=fposmod(travel/.36+i*.65,1.95)/1.95
		var at=Vector2(x-18-age*58,FOOT-2-12*age*age)
		ui.soft_disk(at,(3.5+2*age)*run,Color(1,.96,.82,(1-age)*.78))
	var saved=ui.basis
	var feet=39.5 if actor=="samurai_cheems" else 33.0 if actor=="cloud_cat" else 50.0
	if actor=="portrait":
		var dims=ui.textures[actor].get_size()
		feet=51*minf(1.0,dims.y/dims.x)
	var scale_by=Vector2(1-squash*.6,1+squash)*size_px/102.0
	if actor in ["samurai_cheems","giga_cheems","flower_cat"]: scale_by.x*=-1
	var pose=Transform2D(.08*stride*run-.18*wind+.26*strike,scale_by,0,Vector2.ZERO)
	pose.origin=Vector2(x,FOOT-lift)-pose.basis_xform(Vector2(0,feet))
	ui.basis=saved*pose
	ui.surface.draw_set_transform_matrix(ui.basis)
	ui._draw_outfit(actor,ui.profile.paw if custom else "",ui.profile.aura if custom else "",ui.profile.acc if custom else "",t,stride*run+strike)
	ui.basis=saved
	ui.surface.draw_set_transform_matrix(saved)

static func _rival(ui,key:String,hit:float):
	if hit< -1.4 or hit>.58: return
	var u=clampf((hit-.075)/.50,0,1)
	var x=222-minf(hit,0)*108+85*u
	var h=47-9*smoothstep(-.045,.03,hit)*(1.0-smoothstep(.06,.15,hit))
	var lift=3*absf(sin(hit*10)) if hit<0 else 22*4*u*(1-u)
	var scale_down=1-.42*u
	var alpha=1.0-smoothstep(.54,1,u)
	_shadow(ui,x,16*alpha*smoothstep(0,24,340-x))
	var tex:Texture2D=ui.textures[key]
	var dims=tex.get_size()
	# Crop the entering sprite at the right rim. The flipped image enters face first.
	var cut=clampf(.5-(339-x)/47.0,0,1)
	if cut>=1: return
	ui.local_at(Vector2(x,FOOT-h*.5*scale_down-lift),u*1.54,Vector2(-1,1)*scale_down)
	var dest=Rect2(47*(cut-.5),-h*.5,47*(1-cut),h)
	var src=Rect2(dims.x*cut,0,dims.x*(1-cut),dims.y)
	ui.surface.draw_texture_rect_region(tex,dest,src,Color(1,1,1,alpha))
	ui.surface.draw_set_transform_matrix(ui.basis)

static func _spark(ui,p:Vector2,r:float,angle:float):
	if r<.4: return
	ui.local_at(p,angle,Vector2.ONE*r)
	ui.surface.draw_colored_polygon([Vector2(0,-1),Vector2(.24,-.25),Vector2(.86,0),Vector2(.24,.25),Vector2(0,1),Vector2(-.24,.25),Vector2(-.86,0),Vector2(-.24,-.25)],Color("fff9ba"))
	ui.surface.draw_set_transform_matrix(ui.basis)

static func _hit(ui,t:float):
	if t<0 or t>.44: return
	var p=Vector2(204,FOOT-25)
	var u=clampf(t/.44,0,1)
	var burst=(1-smoothstep(.065,.21,t))*(.72+.28*sin(minf(1,t/.065)*PI*.5))
	if burst>.01:
		for layer in 3:
			var points=PackedVector2Array()
			for i in 16:
				var length=10 if i%2 else 28 if i%4 else 22
				points.append(p+Vector2.from_angle(.38+i*PI/8)*length*burst*(1-.21*layer))
			ui.surface.draw_colored_polygon(points,[Color("c15721"),Color("ffca36"),Color("fffbd8")][layer])
	for i in 5:
		var axis=Vector2.from_angle(-2.8+i*.82)
		var pos=p+axis*(12+32*(1-pow(1-u,3)))+Vector2(0,12*u*u)
		_spark(ui,pos,(1-u)*(6+i%3),u*2+i)

static func scene(ui,rect:Rect2,lg:int,unlocked:bool):
	var saved=ui.basis
	ui.basis=saved.translated_local(rect.position)
	ui.surface.draw_set_transform_matrix(ui.basis)
	var t=ui.vendor_time
	var lap=floori(t/PERIOD)
	var hit=fposmod(t,PERIOD)-2.4 if unlocked else -3.0
	# A short camera hold at impact, with no reset in the distance travelled.
	var travel=t-.12*(lap+smoothstep(-.075,.165,hit)) if unlocked else 0.0
	_landscape(ui,lg,travel)
	_rival(ui,RIVALS[lg][lap%2],hit)
	_runner(ui,t,travel,hit,unlocked)
	_hit(ui,hit)
	ui.basis=saved
	ui.surface.draw_set_transform_matrix(saved)
	ui.box(rect,Color.TRANSPARENT,14,ui.INK,2)

func rewards(ui):
	for j in range(flights.size()-1,-1,-1):
		var flight=flights[j]
		var age=ui.vendor_time-flight.start
		if age>1.1:
			flights.remove_at(j)
			continue
		var coins=(7 if flight.bonus else 4) if flight.gold else 0
		for i in coins+flight.pieces:
			var shard=i>=coins
			var delay=(i-coins if shard else i)*.035+(.07 if shard else 0.0)
			var u=(age-delay)/.72
			if u<=0 or u>1.22: continue
			var end=Header.AVATAR.get_center() if shard else Vector2(Header.GOLD_HIT.position.x+Header.ICON_SIZE*.5,22)
			if u>=1:
				_spark(ui,end+Vector2(12,-5),10*(1.22-u)/.22,i)
				continue
			var start:Vector2=flight.at
			var offset=Vector2((-1 if shard else 1)*(21+(i*31)%60),-46-i%3*12)
			offset.x=clampf(offset.x,20-start.x,370-start.x)
			var p=start+offset*(1-pow(1-minf(1,u/.28),3))
			var fly=smoothstep(.23,1,u)
			p=p.lerp(end,fly)+Vector2(0,-55*sin(fly*PI))
			var span=(21+4*sin(u*PI))*smoothstep(0,.11,u)*(1-.42*fly)
			ui.sprite("cat-shard" if shard else "ui_coin",p,Vector2.ONE*span,sin(u*PI)*(.4 if shard else -.35))
