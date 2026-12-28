extends RefCounted
const Weekly=preload("res://weekly.gd")
const Event=preload("res://events.gd")
const Tone=preload("res://drawing.gd").ButtonTone
const GREEN=Color("206445")
const TEAL=Color("16645d")

static func entry(ui):
	var week=ui.week_preview
	var progress=ui.profile.week_run
	var height=521 if progress else 474
	var y=(ui.page_height-height)*.5
	var guest=week.guest
	ui._sheet(Event.TRIAL,y,height,"","back",TEAL)
	var banner=Rect2(28,y+69,334,156)
	ui.box(banner,Color("194554"),15,ui.INK,2)
	var center=banner.position+Vector2(76,77)
	ui.surface.draw_texture_rect(ui.DUEL_LIGHT,Rect2(center-Vector2.ONE*74,Vector2.ONE*148),false,Color("87fff0"))
	ui.sticker(ui.SKINS[guest],center,Vector2.ONE*126,2)
	var cx=262
	ui.text_at("Mèo mượn tuần này",Vector2(cx,y+94),13,Color("a2f4df"),0,174)
	ui.text_at(ui.TITLES[guest],Vector2(cx,y+121),22,ui.PAPER,2,176)
	var moves=Weekly.Index.BY_SKIN[guest]
	for i in moves.size():
		var at=Vector2(cx+46*(i-(moves.size()-1)*.5),y+160)
		ui.box(Rect2(at-Vector2.ONE*19,Vector2.ONE*38),ui.PAPER,10,ui.INK,2)
		ui.sprite(moves[i],at,Vector2.ONE*31)
	ui.text_at("1.000 máu  ·  Chiêu 1 sao",Vector2(cx,y+200),13,ui.WHITE,0,182)
	ui.text_at("15 vòng  ·  8 trận  ·  "+week.dates(),Vector2(195,y+250),16,ui.INK,0,326)
	ui.text_at("Mọi người dùng cùng mèo và bộ thẻ.",Vector2(195,y+275),14,ui.PLUM,0,331)
	ui.text_at("Ưu tiên ít lần đấu lại, sau đó xét thời gian.",Vector2(195,y+295),13,ui.PLUM,0,331)
	var score=ui.profile.week_best
	var record=Weekly.score_label(score) if score else "Chưa có kỷ lục"
	ui.box(Rect2(28,y+312,334,72),Color("d8f3dd"),13,Color("5a8971"),1.5)
	ui.text_at("Kỷ lục cá nhân tuần này",Vector2(195,y+333),14,GREEN)
	ui.text_at(record,Vector2(195,y+361),18,ui.INK,0,311)
	if not progress:
		ui.button(Rect2(28,y+400,334,54),"Thử phá kỷ lục" if score else "Bắt đầu thử thách","weekly_play",null,Tone.GOLD,18)
	elif ui.confirm_restart:
		ui.text_at("Bỏ lượt đang chơi? Kỷ lục vẫn được giữ.",Vector2(195,y+406),14,ui.BRICK,0,322)
		ui.button(Rect2(28,y+435,153,59),"Hủy","weekly_reset","cancel",Tone.CREAM,17)
		ui.button(Rect2(192,y+435,170,59),"Chơi từ đầu","weekly_reset","confirm",Tone.RED,17)
	else:
		ui.text_at("Lượt này  ·  "+Weekly.score_label(progress),Vector2(195,y+406),14,ui.PLUM,0,322)
		ui.button(Rect2(28,y+435,115,59),"Từ đầu","weekly_reset","ask",Tone.CREAM,16)
		ui.button(Rect2(153,y+435,209,59),"Tiếp tục  ·  %d/8 trận"%progress.get("wins",0),"weekly_play",null,Tone.GOLD,16)

static func recap(ui,top:float,win:bool):
	var result=ui.route.data
	var previous=ui.trial.previous
	var title="Đã vượt 15 vòng" if win else "Đã thắng %d/8 trận"%ui.route.wins
	if win and ui.trial.new_best: title="Kỷ lục cá nhân mới!"
	ui.text_at(title,Vector2(195,top+33),20,GREEN if win else ui.PLUM,0,298)
	var values=[str(result.get("losses",0)),Weekly.time_label(result.ticks)]
	for i in 2:
		var x=119+152*i
		ui.box(Rect2(x-71,top+60,142,84),Color("ffe6af" if i==0 else "cbefe6"),13,ui.INK,2)
		ui.text_at(["Lần đấu lại","Thời gian đấu"][i],Vector2(x,top+81),14,ui.PLUM)
		ui.text_at(values[i],Vector2(x,top+116),23,ui.INK,0,126)
	var hint="Giữ nguyên thẻ khi đấu lại"
	var note="Thời gian đấu được quy về tốc độ ×1"
	if win:
		hint="Tuần mới bắt đầu lúc 0h thứ Hai"
		if previous: hint="Kỷ lục trước  ·  "+Weekly.score_label(previous)
	elif ui.trial.retry_hint(result):
		hint=ui.trial.retry_hint(result)
		note="Về sự kiện  ›  Từ đầu"
	ui.text_at(hint,Vector2(195,top+175),14,ui.INK,0,304)
	ui.text_at(note,Vector2(195,top+207),13,ui.PLUM,0,306)
