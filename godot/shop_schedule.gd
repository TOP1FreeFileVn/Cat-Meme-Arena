extends RefCounted

const Packs=preload("res://cat_packs.gd")
# UTC seconds. No entry means permanent. Intervals include start but exclude end.
var windows={}
var now:int=0
var clock_delta:=0
const CACHE="user://shop_events_v1.json"
const URL="https://catarena.pages.dev/api/shop-events"
var request:HTTPRequest
var endpoint=URL
var next_fetch:=0

func setup(parent):
	if OS.is_debug_build() and "--local-events" in OS.get_cmdline_user_args():
		endpoint="http://127.0.0.1:8791/api/shop-events"
	elif "--test" in OS.get_cmdline_user_args(): return
	elif FileAccess.file_exists(CACHE):
		var saved=JSON.parse_string(FileAccess.get_file_as_string(CACHE))
		if saved is Array: configure(saved)
	now=timestamp()
	request=HTTPRequest.new()
	request.timeout=6
	request.body_size_limit=8192
	request.max_redirects=0
	parent.add_child(request)
	request.request_completed.connect(_loaded)
	poll()

func timestamp()->int:
	return int(Time.get_unix_time_from_system())+clock_delta

func poll():
	if not request or Time.get_ticks_msec()<next_fetch: return
	next_fetch=Time.get_ticks_msec()+(5000 if endpoint!=URL else 60000)
	if request.get_http_client_status()==HTTPClient.STATUS_DISCONNECTED:
		request.request(endpoint)

func _loaded(result,code,_headers,body):
	if result!=HTTPRequest.RESULT_SUCCESS or code!=200: return
	var data=JSON.parse_string(body.get_string_from_utf8())
	if not data is Dictionary or not data.get("windows") is Array: return
	if typeof(data.get("now")) not in [TYPE_INT,TYPE_FLOAT]: return
	var old=windows.duplicate()
	if not configure(data.windows): return
	clock_delta=int(data.now)-int(Time.get_unix_time_from_system())
	now=timestamp()
	if old==windows: return
	if endpoint==URL:
		var file=FileAccess.open(CACHE,FileAccess.WRITE)
		if file: file.store_string(JSON.stringify(data.windows))
	changed.emit()

signal changed

func configure(rows:Array)->bool:
	var next={}
	for row in rows:
		if not row is Dictionary: return false
		for key in ["id","start","end"]:
			var value=row.get(key)
			if typeof(value) not in [TYPE_FLOAT,TYPE_INT] or value!=int(value): return false
		var id=int(row.id)
		if id not in Packs.TEAMS or id in next or row.start<0 or row.end<=row.start: return false
		next[id]=[int(row.start),int(row.end)]
	windows=next
	return true

func available(id:int)->bool:
	if id==Packs.MYSTERY: return true
	if id not in Packs.TEAMS: return false
	return not windows.has(id) or (now>=windows[id][0] and now<windows[id][1])

func visible_teams():
	return Packs.TEAMS.keys().filter(available)

func team_for(cat:int):
	for id in visible_teams():
		if cat in Packs.TEAMS[id]: return id
	return Packs.MYSTERY

func remaining(id:int)->int:
	return windows[id][1]-now if windows.has(id) and available(id) else 0

static func countdown(seconds:int)->String:
	@warning_ignore("integer_division")
	return "%02d:%02d:%02d"%[seconds/3600,seconds/60%60,seconds%60]
