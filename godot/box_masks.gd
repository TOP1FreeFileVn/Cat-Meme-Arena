extends RefCounted
## One shared alpha atlas. Rows are corner radii, columns are stroke widths.
## A nine-patch preserves the corner radius when a meter or button changes size.
const MAX_RADIUS=24
const MAX_EDGE=4
const CELL=54
const WIDTH=CELL*(MAX_EDGE+1)
const HEIGHT=CELL*MAX_RADIUS
static var atlas:ImageTexture

static func prepare():
	if atlas or DisplayServer.get_name()=="headless": return
	var image=Image.create(WIDTH,HEIGHT,false,Image.FORMAT_RGBA8)
	image.fill(Color(1,1,1,0))
	for r in range(1,MAX_RADIUS+1):
		var size=2*r+2
		var top=(r-1)*CELL+1
		for y in r+1:
			for x in r+1:
				# Signed distance to a rounded corner, sampled at pixel centres.
				var d=r-Vector2(maxf(r-x-.5,0),maxf(r-y-.5,0)).length()
				for w in mini(r,MAX_EDGE)+1:
					var alpha=clampf(d+.5,0,1)
					if w: alpha-=clampf(d-w+.5,0,1)
					if alpha<=0: continue
					var tint=Color(1,1,1,alpha)
					var left=w*CELL+1
					image.set_pixel(left+x,top+y,tint)
					image.set_pixel(left+size-1-x,top+y,tint)
					image.set_pixel(left+x,top+size-1-y,tint)
					image.set_pixel(left+size-1-x,top+size-1-y,tint)
	atlas=ImageTexture.create_from_image(image)

static func patch(canvas:RID,rect:Rect2,r:int,b:int,w:int,tint:Color):
	if b!=r:
		# Split on a straight section, retaining round corners on both halves.
		var top=Rect2(rect.position,Vector2(rect.size.x,r+1))
		var bottom=rect.grow_side(SIDE_TOP,-r-1)
		RenderingServer.canvas_item_add_nine_patch(canvas,top,Rect2(w*CELL+1,(r-1)*CELL+1,2*r+2,r+1),
			atlas.get_rid(),Vector2(r,r),Vector2(r,0),0,0,w==0,tint)
		RenderingServer.canvas_item_add_nine_patch(canvas,bottom,Rect2(w*CELL+1,(b-1)*CELL+b+2,2*b+2,b+1),
			atlas.get_rid(),Vector2(b,0),Vector2(b,b),0,0,w==0,tint)
		return
	var margin=Vector2(r,r)
	var src=Rect2(w*CELL+1,(r-1)*CELL+1,2*r+2,2*r+2)
	RenderingServer.canvas_item_add_nine_patch(canvas,rect,src,atlas.get_rid(),margin,margin,
		RenderingServer.NINE_PATCH_STRETCH,RenderingServer.NINE_PATCH_STRETCH,w==0,tint)

static func paint(surface:CanvasItem,rect:Rect2,fill:Color,r:int,b:int,edge:Color,w:int,depth:int) -> bool:
	if not atlas or maxi(r,b)>MAX_RADIUS or w<0 or w>MAX_EDGE or w>=mini(r,b): return false
	if rect.size.x<2*maxi(r,b) or rect.size.y<r+b+int(r!=b)*2: return false
	if w and fill.a>0 and edge.a<1: return false
	var canvas=surface.get_canvas_item()
	if depth: patch(canvas,Rect2(rect.position+Vector2(0,depth),rect.size),r,b,0,Color("170d1e9e"))
	if w and fill.a==1:
		patch(canvas,rect,r,b,0,edge)
		patch(canvas,rect.grow(-w),r-w,b-w,0,fill)
	else:
		if fill.a>0: patch(canvas,rect.grow(-w),r-w,b-w,0,fill)
		if w: patch(canvas,rect,r,b,w,edge)
	return true
