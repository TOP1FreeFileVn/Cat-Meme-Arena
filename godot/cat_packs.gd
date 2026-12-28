extends RefCounted
## The mystery pack is also used for daily and earned openings.
const MYSTERY=-1
# The lead cat sets the wrapper colour and price. Each trio has three tiers.
# Keep offer 9 stable for scheduled sales. Its featured fighter is Samurai Cheems.
const TEAMS={9:[10,2,5],8:[8,2,3],6:[6,7,4],13:[13,14,11],7:[7,12,10]}
const NAMES={9:"Hội võ sĩ",8:"Bộ ba siêu lực",6:"Hội tinh quái",13:"Biệt đội chill",7:"Đội đột kích"}
const PRICES=[30,50,60,70,80,100]
# Keep the printed featured rates. Others get one fifth of the same tier.
const RATE_UP=5
const DRAWS=1000*RATE_UP
const BASE=[0,30,18,10,5,2]
const RANDOM_PERCENT=8
const SHARD_MIN=2
const SHARD_MAX=5
const DUPLICATE_SHARDS=6
# Original balance bands 1–2 are blue, 3–4 purple, 5 legendary.
const UNLOCK_SHARDS=[0,40,40,70,70,120]
const TIER_WEIGHT=[10,3,1]
const OWNED_WEIGHT=8

# One table for both the drawn card and its displayed odds. A mystery card
# can feed an owned cat until it has enough shards for the last star.
static func card_weights(pool:Array,locked:Array,offer:int=MYSTERY)->Dictionary:
	var weights={}
	for cat in pool:
		if cat==preload("res://buffs/cheems_fusion.gd").RESULT: continue
		var base=TIER_WEIGHT[preload("res://progression.gd").CAT_TIERS[cat]]
		var factor=weight(offer,cat) if offer!=MYSTERY else (1 if cat in locked else OWNED_WEIGHT)
		weights[cat]=base*factor
	return weights

static func total_weight(weights:Dictionary)->int:
	var total=0
	for value in weights.values(): total+=value
	return total

static func pick_card(weights:Dictionary)->int:
	var roll=randi_range(1,total_weight(weights))
	for cat in weights:
		roll-=weights[cat]
		if roll<=0: return cat
	return -1

static func team_of(cat:int):
	for id in TEAMS:
		if cat in TEAMS[id]: return id
	return MYSTERY

static func weight(id:int,cat:int):
	return RATE_UP if cat in TEAMS[id] else 1

static func percent(value:int):
	var label="%.2f"%(100.0*value/DRAWS)
	return label.trim_suffix("0").trim_suffix("0").trim_suffix(".").replace(".",",")+"%"

# Normalized portrait windows on the existing in-game sprites. The bottom
# fold of the wrapper sits in front of the portrait like a printed pocket.
const FACES={
	2:Rect2(.11,0,.78,.74), 3:Rect2(0,0,1,.8),
	4:Rect2(.3,0,.7,.555), 5:Rect2(.18,0,.64,.48),
	6:Rect2(.12,0,.81,.61), 7:Rect2(0,0,1,.74),
	8:Rect2(.11,0,.89,.8), 9:Rect2(.08,0,.71,.51),
	10:Rect2(0,0,.69,.60), 11:Rect2(.443,0,.557,.63),
	12:Rect2(0,0,.81,.47), 13:Rect2(0,0,1,.71), 14:Rect2(0,0,1,.54)
}

static func _panel(canvas,points,color):
	canvas.draw_colored_polygon(PackedVector2Array(points),color)

# Draw in the same 240 x 324 design space as the original tear animation.
# The seal and the lower crimp come from the same foil texture at every size.
static func print_front(ui,lobby,id:int,origin:Vector2,scale_by:float,cut:=0.0):
	var canvas=ui.surface
	var ink=ui.INK
	ui.local_at(origin,0,Vector2.ONE*scale_by)
	var tone=Color(lobby.TIER_COLORS[lobby.CAT_TIERS[id]])
	var shadow=tone.lerp(Color("391d41"),.68)
	var foil:Texture2D=ui.textures["pack-mystery"]
	var ratio=foil.get_size()/Vector2(240,324)
	var seal=Rect2(0,cut,240,66-cut)
	var crimp=Rect2(0,295,240,29)
	canvas.draw_texture_rect_region(foil,seal,Rect2(seal.position*ratio,seal.size*ratio))
	canvas.draw_texture_rect_region(foil,crimp,Rect2(crimp.position*ratio,crimp.size*ratio))
	canvas.draw_rect(Rect2(11,65,218,196),tone)
	for side in [-1,1]:
		var x=120+109*side
		_panel(canvas,[Vector2(x,65),Vector2(x-10*side,65),Vector2(x-16*side,121),Vector2(x-9*side,150),Vector2(x-20*side,244),Vector2(x,264)],tone.darkened(.16))
		canvas.draw_line(Vector2(x-20*side,82),Vector2(x-25*side,104),Color("ffffffbb"),5,true)
	# The two foreground portraits overlap the lead cat's shoulders.
	for slot in 3:
		var member=TEAMS[id][slot]
		var texture:Texture2D=ui.textures[ui.SKINS[member]]
		var part=FACES[member]
		var src=Rect2(part.position*texture.get_size(),part.size*texture.get_size())
		var bounds=Vector2(150,138) if slot==0 else Vector2(103,108)
		var wh=src.size*minf(bounds.x/src.size.x,bounds.y/src.size.y)
		var center=[120,65,175][slot]
		var y=74 if slot==0 else 257-wh.y
		var dst=Rect2(Vector2(center-wh.x*.5,y),wh)
		for i in 6:
			var offset=Vector2.from_angle(i*TAU/6)*3.0
			canvas.draw_texture_rect_region(texture,Rect2(dst.position+offset,wh),src,Color(12,12,12))
		canvas.draw_texture_rect_region(texture,dst,src)
	var edge=PackedVector2Array([Vector2(10,210),Vector2(51,221),Vector2(45,211),Vector2(120,230),Vector2(195,211),Vector2(189,221),Vector2(230,210)])
	for i in edge.size(): edge[i].y+=35
	var band=edge.duplicate()
	band.append_array(PackedVector2Array([Vector2(226,275),Vector2(222,296),Vector2(18,296),Vector2(14,275)]))
	canvas.draw_colored_polygon(band,shadow)
	for side in [-1,1]:
		var corner=Vector2(120+side*103,291)
		_panel(canvas,[corner,corner+Vector2(-side*71,0),corner+Vector2(-side*30,-10),corner+Vector2(-side*43,-14),corner+Vector2(0,-27)],tone)
		var glint=Vector2(120+side*75,106)
		var diamond=PackedVector2Array()
		for j in 8:
			diamond.append(glint+Vector2.from_angle(j*PI/4)*Vector2(11,17)*(.35 if j%2 else 1.0))
		canvas.draw_colored_polygon(diamond,Color("fff592"))
		diamond.append(diamond[0])
		canvas.draw_polyline(diamond,ink,3,true)
	canvas.draw_polyline(edge,ink,12,true)
	canvas.draw_polyline(edge,Color("ffe388"),6,true)
	for side in [-1,1]:
		var x=120+side*106
		canvas.draw_polyline([Vector2(x+side*3,64),Vector2(x+side*6,160),Vector2(x,275),Vector2(x-side*4,295)],ink,7,true)
	canvas.draw_line(Vector2(16,295),Vector2(224,295),ink,5,true)
	canvas.draw_set_transform_matrix(ui.basis)

# The shop never tears these illustrations. Bake the art with tools/bake_shop_prints.gd
# so scrolling doesn't redraw every portrait outline.
const PRINTS=preload("res://art/pack_shop_prints.png")
static func dots(ui,y:float,height:float):
	var spacing=(height-30.0)/6.0
	var area=Rect2(16,y+13-.65*spacing,112,7.5*spacing)
	ui.surface.draw_texture_rect_region(PRINTS,area,Rect2(248*TEAMS.size(),0,224,300),Color("ffffff5a"))

static func icon(ui,id:int,at:Vector2,height:float):
	if id==MYSTERY:
		ui.sprite("pack-mystery",at,Vector2.ONE*height)
	else:
		var wh=Vector2(240,324)*(height/324.0)
		var src=Rect2(4+TEAMS.keys().find(id)*248,6,240,324)
		ui.surface.draw_set_transform_matrix(ui.basis)
		ui.surface.draw_texture_rect_region(PRINTS,Rect2(at-wh*.5,wh),src)
