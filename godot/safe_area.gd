extends RefCounted

# System rectangles use physical screen pixels. Store fractions of the game
# window so canvas stretch and each full-screen overlay apply them only once.
static var insets:=Vector4.ZERO
static var mobile:=OS.has_feature("android") or OS.has_feature("ios")

static func measure(window:Rect2,safe:Rect2,cutouts:Array) -> Vector4:
	if not window.has_area(): return Vector4.ZERO
	var area=window.intersection(safe)
	if not area.has_area(): area=window
	for cutout in cutouts:
		var r=window.intersection(Rect2(cutout))
		if not r.has_area(): continue
		var gaps=[r.end.x-window.position.x,r.end.y-window.position.y,window.end.x-r.position.x,window.end.y-r.position.y]
		var margin=Vector4.ZERO
		var edge=gaps.find(gaps.min())
		margin[edge]=gaps[edge]
		area=area.intersection(window.grow_individual(-margin.x,-margin.y,-margin.z,-margin.w))
	if not area.has_area(): return Vector4.ZERO
	var tl=(area.position-window.position)/window.size
	var br=(window.end-area.end)/window.size
	return Vector4(tl.x,tl.y,br.x,br.y)

static func refresh():
	if not mobile: return
	var window=Rect2(DisplayServer.window_get_position(),DisplayServer.window_get_size())
	insets=measure(window,Rect2(DisplayServer.get_display_safe_area()),DisplayServer.get_display_cutouts())

static func content(size:Vector2) -> Rect2:
	var full=Rect2(Vector2.ZERO,size)
	if not mobile or not full.has_area(): return full
	var unit=minf(size.x/390.0,size.y/690.0)
	var left=maxf(4*unit,insets.x*size.x)
	var top=maxf(8*unit,insets.y*size.y)
	var right=maxf(4*unit,insets.z*size.x)
	var bottom=maxf(10*unit,insets.w*size.y)
	var area=full.grow_individual(-left,-top,-right,-bottom)
	return area if area.has_area() else full
