extends RefCounted

const TITLE="Lễ hội 7 ngày"
const ROAD=0
const PACKS=1
const RANK=2
const GOALS=[[1,3,5,8,12,16,21],[1,2,4,6,8,10,14],[1,2,3,4,5,7,10]]
const GEMS=[50,75,100,125,150,200,300]
# 350 gems per completed week move from pack openings to daily (7 x 30)
# and weekly (140) activity. Keep already running festivals on their original table.
const PACK_GEMS=[30,50,70,85,105,130,180]
const BAGS=[0,0,1,0,1,0,0]
const GIFTS=[["acc_crown","acc_halo","acc_horns"],["aura_bolt","aura_ghost","aura_toxic"],["lucky","dino","box","mitten"]]
const DAY=86400
const PERIOD=7*DAY

static func _new_cycle(p,start:int,cycle:int):
	var prizes=[]
	for pool in GIFTS:
		var pick=pool[cycle%pool.size()]
		for i in pool.size():
			var key=pool[(cycle+i)%pool.size()]
			if key not in p.purchased:
				pick=key
				break
		prizes.append(pick)
	p.festival={"start":start,"cycle":cycle,"counts":[0,0,0],"paid":[0,0,0],"prizes":prizes,"converted":[],"split_gems":true}

static func gems_for(state:Dictionary,track:int,step:int)->int:
	if track==PACKS and state.get("split_gems",false): return PACK_GEMS[step]
	return GEMS[step]

# Compare local calendar dates, not elapsed hours (daylight saving).
static func sync(p,date:String,goods:Dictionary):
	var now=Time.get_unix_time_from_datetime_string(date)
	if p.festival.is_empty():
		_new_cycle(p,now,0)
		return
	var old=p.festival
	if now<old.start+PERIOD: return
	# Settle even if the player went offline before pressing Claim.
	for track in GOALS.size():
		_pay(p,track,goods,_earned(p,track))
	var skipped=floori(float(now-old.start)/PERIOD)
	_new_cycle(p,old.start+skipped*PERIOD,old.cycle+skipped)

static func days_left(p)->int:
	return clampi(7-floori(float(Time.get_unix_time_from_datetime_string(p.day)-p.festival.start)/DAY),1,7)

static func add(p,track:int,amount:=1):
	if amount<=0 or p.festival.is_empty(): return
	var counts=p.festival.counts
	counts[track]=mini(GOALS[track].back(),counts[track]+amount)

static func _earned(p,track:int)->int:
	var count=0
	for goal in GOALS[track]:
		if p.festival.counts[track]<goal: break
		count+=1
	return count

static func current_day(p)->int:
	return GEMS.size()+1-days_left(p)

# Wins and openings count immediately. Each calendar day releases one milestone
# per track, including any previous days that were earned but not collected.
static func reached(p,track:int)->int:
	return mini(_earned(p,track),current_day(p))

static func waiting_for_day(p,track:int)->bool:
	var paid=p.festival.paid[track]
	return paid>=current_day(p) and paid<_earned(p,track)

static func ready(p,track:int)->bool:
	return reached(p,track)>p.festival.paid[track]

static func pending(p)->int:
	if p.get("festival",{}).is_empty(): return -1
	for track in GOALS.size():
		if ready(p,track): return track
	return -1

static func claim(p,track:int,goods:Dictionary)->Dictionary:
	if track<0 or track>=GOALS.size() or not ready(p,track): return {}
	return _pay(p,track,goods,reached(p,track))

static func _pay(p,track:int,goods:Dictionary,end:int)->Dictionary:
	var state=p.festival
	if end<=state.paid[track]: return {}
	var reward={"gems":0,"packs":0,"item":""}
	for step in range(state.paid[track],end):
		reward.gems+=gems_for(state,track,step)
		reward.packs+=BAGS[step]
		if step==GEMS.size()-1:
			var item=state.prizes[track]
			if item in p.purchased:
				reward.gems+=goods[item][1]
				if not state.has("converted"): state.converted=[]
				state.converted.append(track)
			else:
				p.purchased.append(item)
				reward.item=item
	state.paid[track]=end
	p.gems+=reward.gems
	p.packs+=reward.packs
	return reward
