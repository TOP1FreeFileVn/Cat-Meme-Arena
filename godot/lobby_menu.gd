extends RefCounted

const MENU="Menu"
const MAIL="Thư"
const CODE="Giftcode"
const HELP="Hỗ trợ"
const PAGES=[MENU,MAIL,CODE,HELP]
const ROWS=["Cài đặt",MAIL,"Bạn bè","Kèo tự do",CODE,HELP]
const Header=preload("res://lobby_header.gd")
const Lang=preload("res://localization.gd")
enum MailState { UNUSED, PENDING, CLAIMED }
var entry:LineEdit
var topic=0
var error=""

func label(vi:String,en:String):
	return vi if Lang.current=="vi" else en

func attach(ui):
	entry=LineEdit.new()
	entry.hide()
	entry.alignment=HORIZONTAL_ALIGNMENT_CENTER
	entry.max_length=32
	entry.virtual_keyboard_type=LineEdit.KEYBOARD_TYPE_DEFAULT
	entry.add_theme_font_override("font",ui.FONT)
	entry.add_theme_color_override("font_color",ui.INK)
	entry.add_theme_color_override("caret_color",ui.INK)
	entry.add_theme_color_override("font_placeholder_color",Color("856756"))
	for key in ["normal","focus"]:
		entry.add_theme_stylebox_override(key,StyleBoxEmpty.new())
	entry.text_submitted.connect(func(_value):
		if entry.visible: ui._action("save_name" if ui.popup==ui.AVATARS else "redeem",null))
	entry.text_changed.connect(func(_value):
		error=""
		ui.queue_redraw())
	ui.add_child(entry)

func sync_entry(ui):
	var naming=ui.popup==ui.AVATARS
	var show_input=(naming or (ui.popup==CODE and ui.profile.meow_mail==MailState.UNUSED)) and not ui.closing and ui.sheet_age>=ui.ARRIVE
	if not show_input:
		if entry.visible:
			entry.release_focus()
			entry.hide()
			entry.clear()
		return
	var area=ui.screen*(Rect2(38,ui.avatar_top()+68,206,41) if naming else Rect2(46,code_top(ui)+127,298,44))
	if entry.visible and entry.get_rect().is_equal_approx(area): return
	entry.max_length=16 if naming else 32
	if naming and not entry.visible: entry.text=ui.profile.player_name
	entry.add_theme_font_size_override("font_size",roundi((16 if naming else 19)*ui.screen.get_scale().x))
	entry.position=area.position
	entry.size=area.size
	entry.placeholder_text=label("Tên người chơi","Player name") if naming else label("Nhập mã quà tặng","Enter gift code")
	entry.show()

func perform(ui,cmd,arg):
	var p=ui.profile
	match cmd:
		"help_topic":
			if ui.popup==HELP and arg in [0,1,2]: topic=arg
		"redeem":
			if ui.popup!=CODE or p.meow_mail!=MailState.UNUSED or not entry.visible: return
			if entry.text.strip_edges().to_upper()!="MEOW":
				error=label("Mã chưa đúng. Kiểm tra lại nhé!","Check the code and try again.")
				return
			p.meow_mail=MailState.PENDING
			if not ui._save():
				p.meow_mail=MailState.UNUSED
				error=label("Chưa lưu được. Hãy thử lại.","Could not save. Try again.")
				return
			ui.popup=MAIL
		"claim_mail":
			if ui.popup!=MAIL or p.meow_mail!=MailState.PENDING: return
			p.meow_mail=MailState.CLAIMED
			p.packs+=1
			if not ui._save():
				p.packs-=1
				p.meow_mail=MailState.PENDING
				ui.notice("Chưa lưu được quà. Thử lại nhé.")

func draw(ui):
	match ui.popup:
		MENU: dropdown(ui)
		MAIL: mailbox(ui)
		CODE: gift_code(ui)
		HELP: help(ui)

func dropdown(ui):
	var frame=Rect2(9,104,196,12+50*ROWS.size())
	ui.begin_sheet(frame)
	ui.box(frame,ui.PAPER,15,ui.INK,3)
	var labels=["Cài đặt",label(MAIL,"Mail"),"Bạn bè","Kèo tự do",label(CODE,"Gift code"),label(HELP,"Help")]
	for i in ROWS.size():
		var row=Rect2(15,110+i*50,184,50)
		var down=ui._pressed_at(row,"shortcut",ROWS[i])
		if down: ui.box(row,Color("ffde96"),10,ui.INK,0)
		var at=Vector2(41,row.get_center().y+int(down)*2)
		if i==0: Header.draw_gear(ui,at,false,14)
		elif ROWS[i]=="Bạn bè": ui.friends.view.icon(ui,at)
		else: ui.sprite(["","ui_md_invite","","ui_md_sandbox","ui_md_gift","ui_map_book"][i],at,Vector2.ONE*34)
		var title=Lang.localize(labels[i])
		var width=minf(105,ui._label_metrics(title,17).x*.5)
		ui.text_at(title,Vector2(68+width*.5,at.y),16,ui.INK,0,105)
		var arrow=Vector2(183,at.y)
		if (ROWS[i]==MAIL and ui.profile.meow_mail==MailState.PENDING) or (ROWS[i]=="Bạn bè" and ui.friends.alert):
			ui.soft_disk(arrow,7,ui.INK)
			ui.soft_disk(arrow,5,Color("ff5140"))
		else:
			ui.surface.draw_polyline([arrow-Vector2(3,5),arrow+Vector2(2,0),arrow+Vector2(-3,5)],Color("885636"),3,true)
		if i: ui.surface.draw_line(Vector2(25,row.position.y),Vector2(189,row.position.y),Color("e6c391"),1.4)
		ui.targets.append([row,"shortcut",ROWS[i]])

func mailbox(ui):
	var y=roundf((ui.page_height-265)*.5)
	ui._sheet(label(MAIL,"Mail"),y,265,"","back",Color("286986"))
	var state=ui.profile.meow_mail
	var empty=state==MailState.UNUSED
	ui.box(Rect2(30,y+71,330,106),ui.WHITE,13,ui.INK,2)
	ui.sprite("pop_gift" if empty else "pack-mystery",Vector2(83,y+124),Vector2.ONE*80)
	ui.text_at(label("Chưa có thư","No messages") if empty else label("Quà từ mã MEOW","Gift from MEOW"),Vector2(237,y+105),18,ui.INK,0,220)
	ui.text_at(label("Nhập mã để nhận quà","Redeem a code to get a gift") if empty else label("1 túi mèo bí ẩn","1 mystery cat pack"),Vector2(237,y+140),15,Color("73513c"),0,220)
	var btn=Rect2(30,y+193,330,53)
	if empty: ui.button(btn,label("Nhập mã","Enter code"),"shortcut",CODE,ui.ButtonTone.BLUE,17)
	elif state==MailState.PENDING: ui.button(btn,label("Nhận quà","Claim gift"),"claim_mail",null,ui.ButtonTone.GREEN,17)
	else: ui.button(btn,label("Đã nhận · Mở cửa hàng","Claimed · Open shop"),"shortcut","Cửa hàng",ui.ButtonTone.GOLD,16)

func code_top(ui):
	return roundf(minf((ui.page_height-287)*.5,ui.page_height*.13))

func gift_code(ui):
	var y=code_top(ui)
	ui._sheet(label(CODE,"Gift code"),y,287,"","back",Color("9a482f"))
	var used=ui.profile.meow_mail!=MailState.UNUSED
	ui.text_at(label("Mỗi mã chỉ dùng một lần","Each code can be used once"),Vector2(195,y+89),16,ui.INK,0,315)
	ui.box(Rect2(34,y+120,322,58),ui.WHITE,12,ui.INK,2)
	if used: ui.text_at(label("MEOW · Đã dùng","MEOW · Redeemed"),Vector2(195,y+149),18,Color("286144"))
	if error: ui.text_at(error,Vector2(195,y+197),14,Color("942e20"),0,318)
	var btn=Rect2(34,y+215,322,53)
	if used: ui.button(btn,label("Xem thư","View mail"),"shortcut",MAIL,ui.ButtonTone.BLUE,17)
	else: ui.button(btn,label("Đổi mã","Redeem"),"redeem",null,ui.ButtonTone.GREEN,17)

func help(ui):
	var y=roundf((ui.page_height-370)*.5)
	ui._sheet(label(HELP,"Help"),y,370,"","back",Color("246a62"))
	var questions=[label("Nhận quà từ mã thế nào?","How do I redeem a code?"),label("Túi mèo đã nhận ở đâu?","Where is my cat pack?"),label("Đổi âm thanh và ngôn ngữ?","How do I change sound or language?")]
	var answers=[
		[label("Mở Giftcode, nhập mã rồi bấm Đổi mã.","Enter a gift code and tap Redeem."),label("Vào Thư và bấm Nhận quà.","Open Mail and tap Claim gift.")],
		[label("Vào Cửa hàng, tìm Túi mèo bí ẩn.","Find Mystery Cat Pack in the shop."),label("Bấm Mở ×1 để dùng túi đã có.","Tap Open ×1 to use a pack you own.")],
		[label("Mở Cài đặt để chỉnh nhạc và hiệu ứng.","Open Settings for music and effects."),label("Bấm Ngôn ngữ để chọn tiếng hiển thị.","Tap Language to change the display.")]]
	for i in questions.size():
		var row=Rect2(29,y+69+i*61,332,52)
		ui.box(row,Color("d5efde") if i==topic else ui.WHITE,12,Color("26664a") if i==topic else ui.INK,2)
		ui.text_at(questions[i],row.get_center(),15,ui.INK,0,303)
		ui.card_target(row,"help_topic",i,12)
	for i in 2: ui.text_at(answers[topic][i],Vector2(195,y+265+i*23),14,ui.INK,0,325)
	ui.button(Rect2(29,y+309,332,46),[label(CODE,"Gift code"),"Cửa hàng","Cài đặt"][topic],"shortcut",[CODE,"Cửa hàng","Cài đặt"][topic],ui.ButtonTone.GREEN,16)
