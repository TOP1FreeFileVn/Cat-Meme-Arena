extends RefCounted
## Calendar keys use local civil dates. A week starts on Monday at local midnight.
const HUB="Sự kiện"
const CHECKIN="Điểm danh 7 ngày"
const RANKED="Đấu hạng ngày"
const WEEKLY="Quà tuần"
const TRIAL="Thử thách tuần"
const Festival=preload("res://festival.gd")
const PAGES=[CHECKIN,RANKED,TRIAL,WEEKLY,Festival.TITLE]
const GOAL=5

# Calendar boundaries match the local dates used by sync and Festival.sync.
static func remaining(page:String,p,now:Dictionary)->int:
	var midnight=Time.get_unix_time_from_datetime_string(p.day)
	var end=midnight+86400
	if page==Festival.TITLE: end=p.festival.start+Festival.PERIOD
	elif page in [TRIAL,WEEKLY]: end=Time.get_unix_time_from_datetime_string(p.event_week)+7*86400
	return maxi(0,end-midnight-now.hour*3600-now.minute*60-now.second)

static func duration_label(seconds:int,locale:String)->String:
	var units={"vi":[" ngày","g","p"],"ja":["日","時","分"],"zh_CN":["天","时","分"],"zh_TW":["天","時","分"],"ko":["일","시","분"],"th":["วัน","ชม","น"],"fr":["j","h","m"],"de":["T","h","m"],"it":["g","h","m"],"ru":["д","ч","м"],"tr":["g","s","dk"],"id":["hr","j","m"],"pl":["d","g","m"]}.get(locale,["d","h","m"])
	if seconds>=86400:
		return "%d%s %02d%s"%[seconds/86400,units[0],(seconds%86400)/3600,units[1]]
	if seconds<60: return "<1"+units[2]
	return "%02d%s %02d%s"%[seconds/3600,units[1],(seconds%3600)/60,units[2]]

static func monday(date:String)->String:
	var stamp=Time.get_unix_time_from_datetime_string(date)
	var weekday=Time.get_date_dict_from_unix_time(stamp).weekday
	return Time.get_date_string_from_unix_time(stamp-((weekday+6)%7)*86400)

static func sync(profile:Dictionary,date:String):
	var start=monday(date)
	if profile.event_week!=start:
		profile.event_week=start
		profile.week_run={}
		profile.week_best={}
		profile.event_wins=0
		profile.event_claimed=false

static func record(profile:Dictionary,won:bool,campaign:bool,ranked:bool):
	if won and (campaign or ranked):
		profile.event_wins=mini(GOAL,profile.event_wins+1)

static func available(profile:Dictionary)->bool:
	return profile.event_wins>=GOAL and not profile.event_claimed

static func has_reward(profile:Dictionary)->bool:
	return not profile.gift or available(profile) or Festival.pending(profile)>=0

static func claim(profile:Dictionary)->bool:
	if not available(profile): return false
	profile.event_claimed=true
	profile.packs+=1
	return true
