import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from datetime import datetime, timedelta
import calendar

ADMIN_CHAT_ID = "7752091913"

async def send_to_admin(context: ContextTypes.DEFAULT_TYPE, message_text: str):
	try:
		await context.bot.send_message(
			chat_id=ADMIN_CHAT_ID,
			text=message_text,
			parse_mode="HTML"
		)
		print("✅ تم إرسال الرسالة للإدارة")
	except Exception as e:
		print(f"❌ خطأ في إرسال الرسالة للإدارة: {e}")

async def should_ask_arrival_date(service_type):
	"""تحدد ما إذا كان يجب السؤال عن تاريخ الوصول"""
	excluded_services = ["trains", "plane"]  # الخدمات المستثناة
	return service_type not in excluded_services

async def show_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE, service_type: str):
	"""عرض تأكيد الطلب بعد إدخال تاريخ الوصول"""
	
	if service_type == "tourism":
		city = "موسكو" if context.user_data.get('tourism_city') == "tourism_moscow" else "موسكو + بطرسبورغ"
		people = context.user_data.get('tourism_people', '')
		whatsapp = context.user_data.get('tourism_whatsapp', '')
		arrival_date = context.user_data.get('tourism_arrival_date', '')
		notes = context.user_data.get('tourism_notes', 'لا يوجد')
		
		message_text = (
			f"📋 تفاصيل طلبك:\n\n"
			f"الخدمة: برامج سياحية كاملة\n"
			f"المدينة: {city}\n"
			f"عدد الأشخاص: {people}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_tourism"
		
	elif service_type == "hotel":
		city = "موسكو" if context.user_data.get('hotel_city') == "hotel_moscow" else "بطرسبورغ"
		stars = "4 نجوم" if context.user_data.get('hotel_stars') == "hotel_4stars" else "5 نجوم"
		hotel_name = context.user_data.get('hotel_name', '')
		start_date = context.user_data.get('hotel_start_date', '')
		end_date = context.user_data.get('hotel_end_date', '')
		rooms = context.user_data.get('hotel_rooms', '')
		breakfast = context.user_data.get('hotel_breakfast', '')
		whatsapp = context.user_data.get('hotel_whatsapp', '')
		arrival_date = context.user_data.get('hotel_arrival_date', '')
		notes = context.user_data.get('hotel_notes', 'لا يوجد')
		
		message_text = (
			f"📋 تفاصيل حجز الفندق:\n\n"
			f"المدينة: {city}\n"
			f"نوع الفندق: {stars}\n"
			f"اسم الفندق: {hotel_name}\n"
			f"من: {start_date}\n"
			f"إلى: {end_date}\n"
			f"عدد الغرف: {rooms}\n"
			f"الإفطار: {breakfast}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_hotel"
	
	elif service_type == "event":
		# جمع جميع الفعاليات المختارة
		events_data = context.user_data.get('events_data', {})
		events_text = ""
		
		for city, events in events_data.items():
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			events_text += f"\n🏙 {city_name}:\n"
			for event_name, event_date in events:
				events_text += f"   • {event_name} - {event_date}\n"
		
		event_whatsapp = context.user_data.get('event_whatsapp', '')
		arrival_date = context.user_data.get('event_arrival_date', '')
		notes = context.user_data.get('event_notes', 'لا يوجد')
		
		message_text = (
			f"📋 تفاصيل حجز الفعاليات:\n\n"
			f"الفعاليات المختارة:{events_text}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {event_whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_event"
		
	elif service_type == "tours":
		city = "موسكو" if context.user_data.get('tours_city') == "tours_moscow" else "بطرسبورغ"
		people = context.user_data.get('tours_people', '')
		tours_count = context.user_data.get('tours_count', '')
		tours_whatsapp = context.user_data.get('tours_whatsapp', '')
		arrival_date = context.user_data.get('tours_arrival_date', '')
		notes = context.user_data.get('tours_notes', 'لا يوجد')
	
		message_text = (
			f"📋 تفاصيل حجز الجولات:\n\n"
			f"المدينة: {city}\n"
			f"عدد الأشخاص: {people}\n"
			f"عدد الجولات: {tours_count}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {tours_whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_tours_final"
		
	elif service_type == "cabin":
		city = "موسكو" if context.user_data.get('cabin_city') == "cabin_moscow" else "بطرسبورغ"
		start_date = context.user_data.get('cabin_start_date', '')
		end_date = context.user_data.get('cabin_end_date', '')
		people = context.user_data.get('cabin_people', '')
		whatsapp = context.user_data.get('cabin_whatsapp', '')
		arrival_date = context.user_data.get('cabin_arrival_date', '')
		notes = context.user_data.get('cabin_notes', 'لا يوجد')
		
		message_text = (
			f"📋 تفاصيل حجز الأكواخ:\n\n"
			f"المدينة: {city}\n"
			f"من: {start_date}\n"
			f"إلى: {end_date}\n"
			f"عدد الأشخاص: {people}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_cabin"
		
	elif service_type == "sim":
		sim_type = context.user_data.get('sim_type', '')
		days = context.user_data.get('sim_days', '')
		quantity = context.user_data.get('sim_quantity', '')
		arrival_date = context.user_data.get('sim_arrival_date', '')
		whatsapp = context.user_data.get('sim_whatsapp', '')
		notes = context.user_data.get('sim_notes', 'لا يوجد')
		
		message_text = (
			f"📋 تفاصيل طلب الشريحة:\n\n"
			f"نوع الشريحة: {sim_type}\n"
			f"عدد الأيام: {days}\n"
			f"عدد الشرائح: {quantity}\n"
			f"تاريخ الوصول: {arrival_date}\n"
			f"رقم الواتساب: {whatsapp}\n"
			f"ملاحظات: {notes}\n\n"
			f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال"
		)
		callback_data = "confirm_sim"

	keyboard = [
		[InlineKeyboardButton("✅ تأكيد وإرسال", callback_data=callback_data)],
		[InlineKeyboardButton("🔙 إلغاء", callback_data="back_start")]
	]
	reply_markup = InlineKeyboardMarkup(keyboard)
	
	if hasattr(update, 'callback_query') and update.callback_query:
		await update.callback_query.edit_message_text(message_text, reply_markup=reply_markup)
	else:
		await update.message.reply_text(message_text, reply_markup=reply_markup)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
	user_name = update.message.from_user.first_name
	
	keyboard = [
		[InlineKeyboardButton("🏖 برامج سياحية كاملة", callback_data="tourism")],
		[InlineKeyboardButton("🏨 حجز فندق", callback_data="hotel")],
		[InlineKeyboardButton("🏡 حجز أكواخ", callback_data="cabin")],
		[InlineKeyboardButton("🎪 حجز فعاليات", callback_data="events")],
		[InlineKeyboardButton("🚌 حجز جولات", callback_data="tours")],
		[InlineKeyboardButton("✈ حجز طيران داخلي", callback_data="plane")],
		[InlineKeyboardButton("🚆 حجز القطار السريع", callback_data="trains")],
		[InlineKeyboardButton("🛂 اصدار تأشيرة", callback_data="visa")],
		[InlineKeyboardButton("📱 شريحة انترنيت", callback_data="sim")]
	]
	
	reply_markup = InlineKeyboardMarkup(keyboard)
	await update.message.reply_text(
		f"مرحباً {user_name}! 🇷🇺\nأهلا بك في شركة روسيا لك مع أبو كريم\nاختر الخدمة:",
		reply_markup=reply_markup
	)

async def handle_documents(update: Update, context: ContextTypes.DEFAULT_TYPE):
	waiting_for = context.user_data.get('waiting_for', '')
	
	if waiting_for.startswith("visa_photo_") or waiting_for.startswith("visa_passport_"):
		if update.message.photo:
			# الحصول على file_id بدلاً من حفظ الملف
			photo_file_id = update.message.photo[-1].file_id
			
			if waiting_for.startswith("visa_photo_"):
				person_num = int(waiting_for.split("_")[2])
				visa_photos = context.user_data.get('visa_photos', [])
				visa_photos.append(photo_file_id)
				context.user_data['visa_photos'] = visa_photos
				
				context.user_data['waiting_for'] = f"visa_passport_{person_num}"
				await update.message.reply_text(f"📄 يرجى إرسال صورة جواز السفر للشخص {person_num}:")
				
			elif waiting_for.startswith("visa_passport_"):
				person_num = int(waiting_for.split("_")[2])
				visa_passports = context.user_data.get('visa_passports', [])
				visa_passports.append(photo_file_id)
				context.user_data['visa_passports'] = visa_passports
				
				people = context.user_data.get('visa_people', 1)
				
				if person_num < people:
					context.user_data['current_person'] = person_num + 1
					context.user_data['waiting_for'] = f"visa_photo_{person_num + 1}"
					await update.message.reply_text(f"📸 يرجى إرسال الصورة الشخصية للشخص {person_num + 1}:")
				else:
					context.user_data['date_type'] = "visa_arrival_date"
					
					keyboard = [
						[InlineKeyboardButton("2025", callback_data="year_2025")],
						[InlineKeyboardButton("2026", callback_data="year_2026")],
						[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
					]
					reply_markup = InlineKeyboardMarkup(keyboard)
					await update.message.reply_text("📅 اختر تاريخ الوصول:", reply_markup=reply_markup)
		else:
			await update.message.reply_text("❌ يرجى إرسال صورة صحيحة")

async def show_year_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, message_text: str):
	keyboard = [
		[InlineKeyboardButton("2025", callback_data="year_2025")],
		[InlineKeyboardButton("2026", callback_data="year_2026")],
		[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
	]
	reply_markup = InlineKeyboardMarkup(keyboard)
	
	if hasattr(update, 'callback_query') and update.callback_query:
		await update.callback_query.edit_message_text(message_text, reply_markup=reply_markup)
	else:
		await update.message.reply_text(message_text, reply_markup=reply_markup)

async def show_month_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, year: int):
	# لسنة 2025: فقط من أكتوبر إلى ديسمبر
	# لسنة 2026: جميع الأشهر
	if year == 2025:
		months = [
			("أكتوبر", 10), ("نوفمبر", 11), ("ديسمبر", 12)
		]
	else:  # 2026
		months = [
			("يناير", 1), ("فبراير", 2), ("مارس", 3),
			("أبريل", 4), ("مايو", 5), ("يونيو", 6),
			("يوليو", 7), ("أغسطس", 8), ("سبتمبر", 9),
			("أكتوبر", 10), ("نوفمبر", 11), ("ديسمبر", 12)
		]
	
	keyboard = []
	row = []
	for i, (month_name, month_num) in enumerate(months):
		row.append(InlineKeyboardButton(month_name, callback_data=f"month_{month_num}"))
		if (i + 1) % 3 == 0 or i == len(months) - 1:
			keyboard.append(row)
			row = []
	
	keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_to_year")])
	reply_markup = InlineKeyboardMarkup(keyboard)
	
	await update.callback_query.edit_message_text(f"اختر الشهر لسنة {year}:", reply_markup=reply_markup)

async def show_day_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, year: int, month: int):
	# الحصول على عدد أيام الشهر
	_, num_days = calendar.monthrange(year, month)
	
	# إنشاء لوحة الأيام (7 أعمدة)
	keyboard = []
	row = []
	
	# إضافة الأرقام من 1 إلى num_days
	for day in range(1, num_days + 1):
		row.append(InlineKeyboardButton(str(day), callback_data=f"day_{day}"))
		if len(row) == 7:
			keyboard.append(row)
			row = []
	
	if row:  # إضافة الصف الأخير إذا كان غير مكتمل
		keyboard.append(row)
	
	keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data=f"back_to_months_{year}")])
	reply_markup = InlineKeyboardMarkup(keyboard)
	
	month_names = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
				   "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
	
	await update.callback_query.edit_message_text(
		f"اختر اليوم لشهر {month_names[month]} {year}:",
		reply_markup=reply_markup
	)

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
	query = update.callback_query
	await query.answer()
	choice = query.data
	
	context.user_data['service'] = choice
	
	# التحقق من الحاجة لسؤال عن تاريخ الوصول
	if await should_ask_arrival_date(choice):
		context.user_data['should_ask_arrival'] = True
	else:
		context.user_data['should_ask_arrival'] = False
	
	if choice == "back_start":
		keyboard = [
			[InlineKeyboardButton("🏖 برامج سياحية كاملة", callback_data="tourism")],
			[InlineKeyboardButton("🏨 حجز فندق", callback_data="hotel")],
			[InlineKeyboardButton("🏡 حجز أكواخ", callback_data="cabin")],
			[InlineKeyboardButton("🎪 حجز فعاليات", callback_data="events")],
			[InlineKeyboardButton("🚌 حجز جولات", callback_data="tours")],
			[InlineKeyboardButton("✈ حجز طيران داخلي", callback_data="plane")],
			[InlineKeyboardButton("🚆 حجز القطار السريع", callback_data="trains")],
			[InlineKeyboardButton("🛂 اصدار تأشيرة", callback_data="visa")],
			[InlineKeyboardButton("📱 شريحة انترنيت", callback_data="sim")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text(
			"مرحباً! 🇷🇺\nأهلا بك في شركة روسيا لك مع أبو كريم\nاختر الخدمة:",
			reply_markup=reply_markup
		)
		return

	# برامج سياحية كاملة
	elif choice == "tourism":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="tourism_moscow")],
			[InlineKeyboardButton("موسكو + بطرسبورغ", callback_data="tourism_both")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏙 اختر المدينة:", reply_markup=reply_markup)

	elif choice in ["tourism_moscow", "tourism_both"]:
		context.user_data['tourism_city'] = choice
		context.user_data['waiting_for'] = "tourism_people"
		await query.edit_message_text("👥 أدخل عدد الأشخاص:")

	elif choice == "confirm_tourism":
		people = context.user_data.get('tourism_people', '1')
		city = "موسكو" if context.user_data.get('tourism_city') == "tourism_moscow" else "موسكو + بطرسبورغ"
		whatsapp = context.user_data.get('tourism_whatsapp', '')
		arrival_date = context.user_data.get('tourism_arrival_date', '')
		notes = context.user_data.get('tourism_notes', 'لا يوجد')

		user_message = f"🎉 تم ارسال طلبك الى قسم الحجوزات ✅\n\nالخدمة: برامج سياحية كاملة\nالمدينة: {city}\nعدد الأشخاص: {people}\nتاريخ الوصول: {arrival_date}\nرقم الواتساب: {whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"📋 طلب جديد - برامج سياحية\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n🏙 المدينة: {city}\n👥 عدد الأشخاص: {people}\n📅 تاريخ الوصول: {arrival_date}\n📱 رقم الواتساب: {whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)

	# حجز فندق
	elif choice == "hotel":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="hotel_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="hotel_petersburg")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏙 اختر المدينة:", reply_markup=reply_markup)
	
	elif choice in ["hotel_moscow", "hotel_petersburg"]:
		context.user_data['hotel_city'] = choice
		keyboard = [
			[InlineKeyboardButton("⭐⭐⭐⭐ 4 نجوم", callback_data="hotel_4stars")],
			[InlineKeyboardButton("⭐⭐⭐⭐⭐ 5 نجوم", callback_data="hotel_5stars")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_city")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏨 اختر نوع الفندق:", reply_markup=reply_markup)
	
	elif choice in ["hotel_4stars", "hotel_5stars"]:
		context.user_data['hotel_stars'] = choice
		stars = "4 نجوم" if choice == "hotel_4stars" else "5 نجوم"
		city = "موسكو" if context.user_data.get('hotel_city') == "hotel_moscow" else "بطرسبورغ"
	
	# فنادق حسب المدينة والتصنيف
		if city == "موسكو":
			if choice == "hotel_4stars":
				hotels = ["mercure arbat", "holiday inn Sucshevsky", "holiday inn lesnaia", "intermark residence", "glenver garden", "artkort"]
			else:
				hotels = ["continental", "The St. Regis Moscow Nikolskaya", "Swissotel krasny holmy", "Ararat Park hayatt Moscow", "The Carlton Moscow", "Stars arbat", "Peter 1"]
		else:  # بطرسبورغ
			if choice == "hotel_4stars":
				hotels = ["sadavaya express", "tetralnaya express", "acqualina"]
			else:
				hotels = ["Corinthia", "Cosmos selection Nevsky"]
	
		keyboard = []
		for hotel in hotels:
			keyboard.append([InlineKeyboardButton(hotel, callback_data=f"hotel_name_{hotel}")])
	# إضافة خيار البحث اليدوي
		keyboard.append([InlineKeyboardButton("🔍 فندق غير موجود في القائمة", callback_data="hotel_manual_search")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_stars")])
	
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text(f"🏩 اختر الفندق في {city} ({stars}):", reply_markup=reply_markup)

	elif choice == "hotel_manual_search":
		context.user_data['waiting_for'] = "hotel_manual_name"
	
		city_choice = context.user_data.get('hotel_city')
		stars_choice = context.user_data.get('hotel_stars')
		stars = "4 نجوم" if stars_choice == "hotel_4stars" else "5 نجوم"
		city = "موسكو" if city_choice == "hotel_moscow" else "بطرسبورغ"
	
		keyboard = [
			[InlineKeyboardButton("🔙 رجوع إلى القائمة", callback_data="back_to_hotel_list")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		
		await query.edit_message_text(f"🏩 الرجاء إدخال اسم الفندق الذي تريد حجزه في {city} ({stars}):", reply_markup=reply_markup)	

	elif choice.startswith("hotel_name_"):
		hotel_name = choice.split("hotel_name_")[1]
		context.user_data['hotel_name'] = hotel_name
		context.user_data['date_type'] = "hotel_start"
		await show_year_selection(update, context, "📅 اختر تاريخ بداية الحجز:")

	elif choice.startswith("hotel_rooms_"):
		rooms = choice.split("_")[2]
		context.user_data['hotel_rooms'] = rooms
		keyboard = [
			[InlineKeyboardButton("🍳 مع إفطار", callback_data="hotel_breakfast_yes")],
			[InlineKeyboardButton("🚫 بلا إفطار", callback_data="hotel_breakfast_no")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_name")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("☕ اختر خيار الإفطار:", reply_markup=reply_markup)
	
	elif choice.startswith("hotel_breakfast_"):
		breakfast = "مع إفطار" if "yes" in choice else "بلا إفطار"
		context.user_data['hotel_breakfast'] = breakfast
		context.user_data['waiting_for'] = "hotel_whatsapp"
		await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")

	elif choice == "confirm_hotel":
		city = "موسكو" if context.user_data.get('hotel_city') == "hotel_moscow" else "بطرسبورغ"
		stars = "4 نجوم" if context.user_data.get('hotel_stars') == "hotel_4stars" else "5 نجوم"
		hotel_name = context.user_data.get('hotel_name', '')
		start_date = context.user_data.get('hotel_start_date', '')
		end_date = context.user_data.get('hotel_end_date', '')
		rooms = context.user_data.get('hotel_rooms', '')
		breakfast = context.user_data.get('hotel_breakfast', '')
		whatsapp = context.user_data.get('hotel_whatsapp', '')
		arrival_date = context.user_data.get('hotel_arrival_date', '')
		notes = context.user_data.get('hotel_notes', 'لا يوجد')
	
		user_message = f"🎉 تم ارسال طلب حجز الفندق الى قسم الحجوزات ✅\n\nالخدمة: حجز فندق\nالمدينة: {city}\nنوع الفندق: {stars}\nاسم الفندق: {hotel_name}\nمن: {start_date}\nالى: {end_date}\nعدد الغرف: {rooms}\nالإفطار: {breakfast}\nتاريخ الوصول: {arrival_date}\nرقم الواتساب: {whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"
	
		admin_message = f"🏨 طلب جديد - حجز فندق\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n🏙 المدينة: {city}\n⭐ النجوم: {stars}\n🏩 الفندق: {hotel_name}\n🛏 الغرف: {rooms}\n📅 من: {start_date}\n📅 إلى: {end_date}\n🍳 الإفطار: {breakfast}\n📅 تاريخ الوصول: {arrival_date}\n📱 الواتساب: {whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)
	
	# أزرار الرجوع
	elif choice == "back_hotel_city":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="hotel_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="hotel_petersburg")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏙 اختر المدينة:", reply_markup=reply_markup)
	
	elif choice == "back_hotel_stars":
		keyboard = [
			[InlineKeyboardButton("⭐⭐⭐⭐ 4 نجوم", callback_data="hotel_4stars")],
			[InlineKeyboardButton("⭐⭐⭐⭐⭐ 5 نجوم", callback_data="hotel_5stars")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_city")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏨 اختر نوع الفندق:", reply_markup=reply_markup)
	
	elif choice == "back_hotel_name":
		city_choice = context.user_data.get('hotel_city')
		stars_choice = context.user_data.get('hotel_stars')
	
		if city_choice and stars_choice:
			stars = "4 نجوم" if stars_choice == "hotel_4stars" else "5 نجوم"
			city = "موسكو" if city_choice == "hotel_moscow" else "بطرسبورغ"
		
			if city == "موسكو":
				if stars_choice == "hotel_4stars":
					hotels = ["mercure arbat", "holiday inn Sucshevsky", "holiday inn lesnaia", "intermark residence", "glenver garden", "artkort"]
				else:
					hotels = ["continental", "The St. Regis Moscow Nikolskaya", "Swissotel krasny holmy", "Ararat Park hayatt Moscow", "The Carlton Moscow", "Stars arbat", "Peter 1"]
			else:  # بطرسبورغ
				if stars_choice == "hotel_4stars":
					hotels = ["sadavaya express", "tetralnaya express", "acqualina"]
				else:
					hotels = ["Corinthia", "Cosmos selection Nevsky"]
		
			keyboard = []
			for hotel in hotels:
				keyboard.append([InlineKeyboardButton(hotel, callback_data=f"hotel_name_{hotel}")])
		# إضافة خيار البحث اليدوي
			keyboard.append([InlineKeyboardButton("🔍 فندق غير موجود في القائمة", callback_data="hotel_manual_search")])
			keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_stars")])
		
			reply_markup = InlineKeyboardMarkup(keyboard)
			await query.edit_message_text(f"🏩 اختر الفندق في {city} ({stars}):", reply_markup=reply_markup)
	elif choice == "back_to_hotel_list":
		city_choice = context.user_data.get('hotel_city')
		stars_choice = context.user_data.get('hotel_stars')
	
		if city_choice and stars_choice:
			stars = "4 نجوم" if stars_choice == "hotel_4stars" else "5 نجوم"
			city = "موسكو" if city_choice == "hotel_moscow" else "بطرسبورغ"
		
			if city == "موسكو":
				if stars_choice == "hotel_4stars":
					hotels = ["mercure arbat", "holiday inn Sucshevsky", "holiday inn lesnaia", "intermark residence", "glenver garden", "artkort"]
				else:
					hotels = ["continental", "The St. Regis Moscow Nikolskaya", "Swissotel krasny holmy", "Ararat Park hayatt Moscow", "The Carlton Moscow", "Stars arbat", "Peter 1"]
			else:  # بطرسبورغ
				if stars_choice == "hotel_4stars":
					hotels = ["sadavaya express", "tetralnaya express", "acqualina"]
				else:
					hotels = ["Corinthia", "Cosmos selection Nevsky"]
			
			keyboard = []
			for hotel in hotels:
				keyboard.append([InlineKeyboardButton(hotel, callback_data=f"hotel_name_{hotel}")])
			# إضافة خيار البحث اليدوي
			keyboard.append([InlineKeyboardButton("🔍 فندق غير موجود في القائمة", callback_data="hotel_manual_search")])
			keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_stars")])
		
			reply_markup = InlineKeyboardMarkup(keyboard)
			await query.edit_message_text(f"🏩 اختر الفندق في {city} ({stars}):", reply_markup=reply_markup)
	# حجز أكواخ
	elif choice == "cabin":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="cabin_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="cabin_petersburg")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏡 اختر المدينة:", reply_markup=reply_markup)

	elif choice in ["cabin_moscow", "cabin_petersburg"]:
		context.user_data['cabin_city'] = choice
		context.user_data['date_type'] = "cabin_start"
		await show_year_selection(update, context, "📅 اختر تاريخ بداية الحجز:")

	# حجز فعاليات

	elif choice == "events":
		context.user_data['events_data'] = {}  # تخزين بيانات الفعاليات
		context.user_data['selected_cities'] = []  # المدن المختارة
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="events_city_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="events_city_petersburg")],
			[InlineKeyboardButton("✅ إنهاء اختيار المدن", callback_data="events_finish_cities")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏙 اختر المدن التي تريد حجز فعاليات فيها:", reply_markup=reply_markup)

	elif choice.startswith("events_city_"):
		city = choice.split("events_city_")[1]
		selected_cities = context.user_data.get('selected_cities', [])
		
		if city not in selected_cities:
			selected_cities.append(city)
			context.user_data['selected_cities'] = selected_cities
		
		keyboard = []
		if "moscow" not in selected_cities:
			keyboard.append([InlineKeyboardButton("موسكو", callback_data="events_city_moscow")])
		if "petersburg" not in selected_cities:
			keyboard.append([InlineKeyboardButton("بطرسبورغ", callback_data="events_city_petersburg")])
	
		keyboard.append([InlineKeyboardButton("✅ إنهاء اختيار المدن", callback_data="events_finish_cities")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_start")])
		
		reply_markup = InlineKeyboardMarkup(keyboard)
	
		cities_text = ", ".join(["موسكو" if c == "moscow" else "بطرسبورغ" for c in selected_cities])
		await query.edit_message_text(f"🏙 المدن المختارة: {cities_text}\n\nاختر المدن الإضافية أو انتهي من الاختيار:", reply_markup=reply_markup)

	elif choice == "events_finish_cities":
		selected_cities = context.user_data.get('selected_cities', [])
		if not selected_cities:
			await query.edit_message_text("❌ لم تختر أي مدينة. الرجاء اختيار مدينة واحدة على الأقل.")
			return
	
		# حفظ المدن المختارة
		context.user_data['events_cities'] = selected_cities
	
		keyboard = []
		for city in selected_cities:
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			keyboard.append([InlineKeyboardButton(f"🎪 إضافة فعاليات في {city_name}", callback_data=f"events_add_{city}")])
	
		keyboard.append([InlineKeyboardButton("✅ إنهاء إضافة الفعاليات", callback_data="events_finish_events")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_events_city_selection")])
	
		reply_markup = InlineKeyboardMarkup(keyboard)
	
		cities_text = ", ".join(["موسكو" if c == "moscow" else "بطرسبورغ" for c in selected_cities])
		await query.edit_message_text(f"🏙 المدن المختارة: {cities_text}\n\nيمكنك إضافة فعاليات لكل مدينة:", reply_markup=reply_markup)
	
# في دالة handle_callback، استبدل الجزء الخاص بـ events_add_ بالكود التالي:
	elif choice.startswith("events_add_"):
		city = choice.split("events_add_")[1]
		context.user_data['current_event_city'] = city
	
		if city == "moscow":
			events = [
				("عربة الهاسكي 🐺", "husky"),
				("البقي العملاق 🚜", "buggy"),
				("سيرك موسكو الكبير 🎪", "circus"),
				("الكروز الملكي البانورامي 🛳", "cruise"),
				("ركوب طائرة الهيليكوبتر 🚁", "helicopter"),
				("المنطاد في سماء موسكو 🎈", "balloon"),
				("تل فريك فوق نهر موسكو 🚡", "cable_car"),
				("الزيبلاين فوق نهر موسكو 🪂", "zipline"),
				("أرض الأحلام 🏰", "dream_land"),
				("عالم البحار 🐠", "aquarium"),
				("اللعب مع الدب 🐻", "bear"),
				("دريفت سيارات BMW الحديثة 🚗", "drift"),
				("كارتينغ 🏎", "karting"),
				("التجربة العسكرية 🎖", "military"),
				("حرب الألوان PUBG 🔫", "paintball"),
				("بانوراما 360 🏙", "panorama"),
				("عالم الحيوانات البحرية 🐬", "marine_animals"),
				("اللعب مع الغزلان 🦌", "deer"),
				("المتحف والملجأ النووي 🚇", "bunker")
			]
		else:
			events = [
				("متحف الارميتاج 🏛", "hermitage"),
				("رحلة نهرية 🚤", "river_trip")
			]
	
		keyboard = []
		for event_name, event_code in events:
			keyboard.append([InlineKeyboardButton(event_name, callback_data=f"event_select_{event_code}_{city}")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_to_events_list")])
	
		reply_markup = InlineKeyboardMarkup(keyboard)
		city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
		await query.edit_message_text(f"🎭 اختر الفعالية في {city_name}:", reply_markup=reply_markup)

	elif choice.startswith("event_select_"):
		parts = choice.split("_")
		if len(parts) >= 4:
			event_code = parts[2]
			city = parts[3]
			
			# حفظ اسم الفعالية بناءً على الكود
			event_names = {
				"husky": "عربة الهاسكي 🐺", "buggy": "البقي العملاق 🚜", "circus": "سيرك موسكو الكبير 🎪",
				"cruise": "الكروز الملكي البانورامي 🛳", "helicopter": "ركوب طائرة الهيليكوبتر 🚁",
				"balloon": "المنطاد في سماء موسكو 🎈", "cable_car": "تل فريك فوق نهر موسكو 🚡", "zipline": "الزيبلاين فوق نهر موسكو 🪂",
				"dream_land": "أرض الأحلام 🏰", "aquarium": "عالم البحار 🐠", "bear": "اللعب مع الدب 🐻",
				"drift": "دريفت سيارات BMW الحديثة 🚗", "karting": "كارتينغ 🏎", "military": "التجربة العسكرية 🎖",
				"paintball": "حرب الألوان PUBG 🔫", "panorama": "بانوراما 360 🏙", 
				"marine_animals": "عالم الحيوانات البحرية 🐬", "deer": "اللعب مع الغزلان 🦌",
				"bunker": "المتحف والملجأ النووي 🚇", "hermitage": "متحف الارميتاج 🏛",
				"river_trip": "رحلة نهرية 🚤"
			}
			
			event_name = event_names.get(event_code, "الفعالية")
			
			# حفظ الفعالية مؤقتاً
			context.user_data['current_event_name'] = event_name
			context.user_data['current_event_city'] = city
			context.user_data['date_type'] = f"event_date_{event_code}_{city}"
			
			await show_year_selection(update, context, f"📅 اختر تاريخ فعالية {event_name}:")
	
	elif choice.startswith("event_confirm_"):
		parts = choice.split("_")
		event_code = parts[2]
		city = parts[3]
	
		# حفظ اسم الفعالية بناءً على الكود
		event_names = {
			"husky": "عربة الهاسكي 🐺", "buggy": "البقي العملاق 🚜", "circus": "سيرك موسكو الكبير 🎪",
			"cruise": "الكروز الملكي البانورامي 🛳", "helicopter": "ركوب طائرة الهيليكوبتر 🚁",
			"balloon": "المنطاد في سماء موسكو 🎈", "cable_car": "تل فريك فوق نهر موسكو 🚡", "zipline": "الزيبلاين فوق نهر موسكو 🪂",
			"dream_land": "أرض الأحلام 🏰", "aquarium": "عالم البحار 🐠", "bear": "اللعب مع الدب 🐻",
			"drift": "دريفت سيارات BMW الحديثة 🚗", "karting": "كارتينغ 🏎", "military": "التجربة العسكرية 🎖",
			"paintball": "حرب الألوان PUBG 🔫", "panorama": "بانوراما 360 🏙", 
			"marine_animals": "عالم الحيوانات البحرية 🐬", "deer": "اللعب مع الغزلان 🦌",
			"bunker": "المتحف والملجأ النووي 🚇", "hermitage": "متحف الارميتاج 🏛",
			"river_trip": "رحلة نهرية 🚤"
		}
	
		event_name = event_names.get(event_code, "الفعالية")
	
		# حفظ الفعالية مؤقتاً
		context.user_data['current_event_name'] = event_name
		context.user_data['current_event_city'] = city
		context.user_data['date_type'] = f"event_date_{event_code}_{city}"
		
		await show_year_selection(update, context, f"📅 اختر تاريخ فعالية {event_name}:")
	
	elif choice == "events_finish_events":
		events_data = context.user_data.get('events_data', {})
		if not events_data:
			await query.edit_message_text("❌ لم تقم بإضافة أي فعاليات. الرجاء إضافة فعالية واحدة على الأقل.")
			return
		
		context.user_data['waiting_for'] = "event_whatsapp"
		await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
	
	elif choice == "back_to_events_list":
		selected_cities = context.user_data.get('selected_cities', [])
	
		keyboard = []
		for city in selected_cities:
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			keyboard.append([InlineKeyboardButton(f"🎪 إضافة فعاليات في {city_name}", callback_data=f"events_add_{city}")])
	
		keyboard.append([InlineKeyboardButton("✅ إنهاء إضافة الفعاليات", callback_data="events_finish_events")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_events_city_selection")])
	
		reply_markup = InlineKeyboardMarkup(keyboard)
	
		cities_text = ", ".join(["موسكو" if c == "moscow" else "بطرسبورغ" for c in selected_cities])
		await query.edit_message_text(f"🏙 المدن المختارة: {cities_text}\n\nيمكنك إضافة فعاليات لكل مدينة:", reply_markup=reply_markup)

	elif choice == "back_events_city_selection":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="events_city_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="events_city_petersburg")],
			[InlineKeyboardButton("✅ إنهاء اختيار المدن", callback_data="events_finish_cities")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🏙 اختر المدن التي تريد حجز فعاليات فيها:", reply_markup=reply_markup)

	elif choice == "confirm_event":
		events_data = context.user_data.get('events_data', {})
		event_whatsapp = context.user_data.get('event_whatsapp', '')
		arrival_date = context.user_data.get('event_arrival_date', '')
		notes = context.user_data.get('event_notes', 'لا يوجد')

		user_message = f"🎉 تم ارسال طلب حجز الفعاليات الى قسم الحجوزات ✅\n\nالخدمة: حجز فعاليات\n\n"
		
		# إضافة تفاصيل الفعاليات
		for city, events in events_data.items():
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			user_message += f"🏙 {city_name}:\n"
			for event_name, event_date in events:
				user_message += f"   • {event_name} - {event_date}\n"
			user_message += "\n"
		
		user_message += f"تاريخ الوصول: {arrival_date}\nرقم الواتساب: {event_whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"🎪 طلب جديد - حجز فعاليات\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n"
	
		# إضافة تفاصيل الفعاليات للإدارة
		for city, events in events_data.items():
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			admin_message += f"🏙 {city_name}:\n"
			for event_name, event_date in events:
				admin_message += f"   • {event_name} - {event_date}\n"
			admin_message += "\n"
		
		admin_message += f"📅 تاريخ الوصول: {arrival_date}\n📱 الواتساب: {event_whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)

	# أزرار الرجوع للفعاليات
	elif choice == "back_to_events_city":
		selected_cities = context.user_data.get('selected_cities', [])
	
		keyboard = []
		for city in selected_cities:
			city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
			keyboard.append([InlineKeyboardButton(f"🎪 إضافة فعاليات في {city_name}", callback_data=f"events_add_{city}")])
	
		keyboard.append([InlineKeyboardButton("✅ إنهاء إضافة الفعاليات", callback_data="events_finish_events")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_events_city_selection")])
	
		reply_markup = InlineKeyboardMarkup(keyboard)
	
		cities_text = ", ".join(["موسكو" if c == "moscow" else "بطرسبورغ" for c in selected_cities])
		await query.edit_message_text(f"🏙 المدن المختارة: {cities_text}\n\nيمكنك إضافة فعاليات لكل مدينة:", reply_markup=reply_markup)

	# حجز جولات
	elif choice == "tours":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="tours_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="tours_petersburg")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🚌 اختر المدينة للجولات:", reply_markup=reply_markup)

	elif choice in ["tours_moscow", "tours_petersburg"]:
		context.user_data['tours_city'] = choice
		context.user_data['waiting_for'] = "tours_people"
		await query.edit_message_text("👥 أدخل عدد الأشخاص:")

	elif choice == "confirm_tours_final":
		city = "موسكو" if context.user_data.get('tours_city') == "tours_moscow" else "بطرسبورغ"
		people = context.user_data.get('tours_people', '')
		tours_count = context.user_data.get('tours_count', '')
		tours_whatsapp = context.user_data.get('tours_whatsapp', '')
		arrival_date = context.user_data.get('tours_arrival_date', '')
		notes = context.user_data.get('tours_notes', 'لا يوجد')

		user_message = f"🎉 تم ارسال طلب حجز الجولات الى قسم الحجوزات ✅\n\nالخدمة: حجز جولات\nالمدينة: {city}\nعدد الأشخاص: {people}\nعدد الجولات: {tours_count}\nتاريخ الوصول: {arrival_date}\nرقم الواتساب: {tours_whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"🚌 طلب جديد - حجز جولات\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n🏙 المدينة: {city}\n👥 الأشخاص: {people}\n🔄 عدد الجولات: {tours_count}\n📅 تاريخ الوصول: {arrival_date}\n📱 الواتساب: {tours_whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)
	# حجز قطار
	elif choice == "trains":
		keyboard = [
			[InlineKeyboardButton("🚆 ذهاب فقط", callback_data="train_one_way")],
			[InlineKeyboardButton("🚆 ذهاب وعودة", callback_data="train_round_trip")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🎫 اختر نوع التذكرة:", reply_markup=reply_markup)

	elif choice in ["train_one_way", "train_round_trip"]:
		context.user_data['train_type'] = choice
		keyboard = [
			[InlineKeyboardButton("موسكو الى بطرسبورغ", callback_data="train_mos_pet")],
			[InlineKeyboardButton("بطرسبورغ الى موسكو", callback_data="train_pet_mos")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_train_type")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("📍 اختر اتجاه الرحلة:", reply_markup=reply_markup)

	elif choice in ["train_mos_pet", "train_pet_mos"]:
		context.user_data['train_direction'] = choice
		context.user_data['waiting_for'] = "train_people"
		await query.edit_message_text("👥 أدخل عدد الأشخاص:")

	elif choice == "confirm_train_final":
		train_type_text = "ذهاب فقط" if context.user_data.get('train_type') == "train_one_way" else "ذهاب وعودة"
		direction = "موسكو الى بطرسبورغ" if context.user_data.get('train_direction') == "train_mos_pet" else "بطرسبورغ الى موسكو"
		people = context.user_data.get('train_people', '')
		departure_date = context.user_data.get('train_departure_date', '')
		return_date = context.user_data.get('train_return_date', '')
		train_whatsapp = context.user_data.get('train_whatsapp', '')
		notes = context.user_data.get('train_notes', 'لا يوجد')

		return_text = f"\nتاريخ العودة: {return_date}" if return_date else ""

		user_message = f"🎉 تم ارسال طلب حجز القطار السريع الى قسم الحجوزات ✅\n\nالخدمة: حجز القطار السريع\nنوع التذكرة: {train_type_text}\nالاتجاه: {direction}\nعدد الأشخاص: {people}\nرقم الواتساب: {train_whatsapp}\nملاحظات: {notes}\nتاريخ الذهاب: {departure_date}{return_text}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"🚆 طلب جديد - حجز القطار السريع\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n🎫 النوع: {train_type_text}\n📍 الاتجاه: {direction}\n👥 الأشخاص: {people}\n📱 الواتساب: {train_whatsapp}\nملاحظات: {notes}\n📅 الذهاب: {departure_date}"

		if return_date:
			admin_message += f"\n📅 العودة: {return_date}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)

	# أزرار الرجوع للقطار
	elif choice == "back_train_type":
		keyboard = [
			[InlineKeyboardButton("🚆 ذهاب فقط", callback_data="train_one_way")],
			[InlineKeyboardButton("🚆 ذهاب وعودة", callback_data="train_round_trip")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🎫 اختر نوع التذكرة:", reply_markup=reply_markup)

	# حجز طيران داخلي
	elif choice == "plane":
		keyboard = [
			[InlineKeyboardButton("✈ ذهاب فقط", callback_data="plane_one_way")],
			[InlineKeyboardButton("✈ ذهاب وعودة", callback_data="plane_round_trip")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🎫 اختر نوع التذكرة:", reply_markup=reply_markup)

	elif choice in ["plane_one_way", "plane_round_trip"]:
		context.user_data['plane_type'] = choice
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="plane_from_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="plane_from_petersburg")],
			[InlineKeyboardButton("سوتشي", callback_data="plane_from_sochi")],
			[InlineKeyboardButton("مورمانسك", callback_data="plane_from_murmansk")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_plane_type")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("📍 اختر مدينة المغادرة:", reply_markup=reply_markup)

	elif choice.startswith("plane_from_"):
		from_city = choice.split("plane_from_")[1]
		context.user_data['plane_from'] = from_city
	
		# تحويل أسماء المدن للعربية
		city_names = {
			"moscow": "موسكو",
			"petersburg": "بطرسبورغ", 
			"sochi": "سوتشي",
			"murmansk": "مورمانسك"
		}
	
		cities = ["moscow", "petersburg", "sochi", "murmansk"]
		cities.remove(from_city)  # إزالة مدينة المغادرة من الخيارات
	
		keyboard = []
		for city in cities:
			keyboard.append([InlineKeyboardButton(city_names[city], callback_data=f"plane_to_{city}")])
		keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_plane_from")])
		
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text(f"📍 اختر مدينة الوصول من {city_names[from_city]}:", reply_markup=reply_markup)

	elif choice.startswith("plane_to_"):
		to_city = choice.split("plane_to_")[1]
		context.user_data['plane_to'] = to_city
		context.user_data['waiting_for'] = "plane_people"
	
		# تحويل أسماء المدن للعربية
		city_names = {
			"moscow": "موسكو",
			"petersburg": "بطرسبورغ", 
			"sochi": "سوتشي",
			"murmansk": "مورمانسك"
		}
	
		from_city = context.user_data.get('plane_from', '')
		await query.edit_message_text(f"👥 أدخل عدد الأشخاص للرحلة من {city_names[from_city]} إلى {city_names[to_city]}:")

	elif choice == "confirm_plane_final":
		plane_type_text = "ذهاب فقط" if context.user_data.get('plane_type') == "plane_one_way" else "ذهاب وعودة"
	
		# تحويل أسماء المدن للعربية
		city_names = {
			"moscow": "موسكو",
			"petersburg": "بطرسبورغ", 
			"sochi": "سوتشي",
			"murmansk": "مورمانسك"
		}
		
		from_city_en = context.user_data.get('plane_from', '')
		to_city_en = context.user_data.get('plane_to', '')
		from_city = city_names.get(from_city_en, from_city_en)
		to_city = city_names.get(to_city_en, to_city_en)
		
		people = context.user_data.get('plane_people', '')
		departure_date = context.user_data.get('plane_departure_date', '')
		return_date = context.user_data.get('plane_return_date', '')
		plane_whatsapp = context.user_data.get('plane_whatsapp', '')
		notes = context.user_data.get('plane_notes', 'لا يوجد')

		return_text = f"\nتاريخ العودة: {return_date}" if return_date else ""

		user_message = f"🎉 تم ارسال طلب حجز الطيران الى قسم الحجوزات ✅\n\nالخدمة: حجز طيران داخلي\nنوع التذكرة: {plane_type_text}\nالمغادرة من: {from_city}\nالوصول الى: {to_city}\nعدد الأشخاص: {people}\nرقم الواتساب: {plane_whatsapp}\nملاحظات: {notes}\nتاريخ الذهاب: {departure_date}{return_text}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"✈ طلب جديد - حجز طيران\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n🎫 النوع: {plane_type_text}\n📍 من: {from_city}\n📍 إلى: {to_city}\n👥 الأشخاص: {people}\n📱 الواتساب: {plane_whatsapp}\nملاحظات: {notes}\n📅 الذهاب: {departure_date}"

		if return_date:
				admin_message += f"\n📅 العودة: {return_date}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)

	# أزرار الرجوع للطيران
	elif choice == "back_plane_type":
		keyboard = [
			[InlineKeyboardButton("✈ ذهاب فقط", callback_data="plane_one_way")],
			[InlineKeyboardButton("✈ ذهاب وعودة", callback_data="plane_round_trip")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("🎫 اختر نوع التذكرة:", reply_markup=reply_markup)
		
	elif choice == "back_plane_from":
		keyboard = [
			[InlineKeyboardButton("موسكو", callback_data="plane_from_moscow")],
			[InlineKeyboardButton("بطرسبورغ", callback_data="plane_from_petersburg")],
			[InlineKeyboardButton("سوتشي", callback_data="plane_from_sochi")],
			[InlineKeyboardButton("مورمانسك", callback_data="plane_from_murmansk")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_plane_type")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("📍 اختر مدينة المغادرة:", reply_markup=reply_markup)

	# اصدار تأشيرة
	elif choice == "visa":
		context.user_data['service'] = "visa"
		context.user_data['waiting_for'] = "visa_people"
		context.user_data['visa_passports'] = []
		context.user_data['visa_photos'] = []
		await query.edit_message_text("👥 أدخل عدد الأشخاص لاصدار التأشيرة:")

	elif choice == "confirm_visa":
		people = context.user_data.get('visa_people', '')
		arrival_date = context.user_data.get('visa_arrival_date', '')
		visa_whatsapp = context.user_data.get('visa_whatsapp', '')
		visa_photos = context.user_data.get('visa_photos', [])
		visa_passports = context.user_data.get('visa_passports', [])
		notes = context.user_data.get('visa_notes', 'لا يوجد')
	
		user_message = f"🎉 تم ارسال طلب اصدار التأشيرة الى قسم المعاملات ✅\n\nالخدمة: اصدار تأشيرة\nعدد الأشخاص: {people}\nتاريخ الوصول: {arrival_date}\nرقم الواتساب: {visa_whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"🛂 طلب جديد - اصدار تأشيرة\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n👥 الأشخاص: {people}\n📅 الوصول: {arrival_date}\n📱 الواتساب: {visa_whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)
	
		# إرسال الصور للإدارة
		for i, (photo_id, passport_id) in enumerate(zip(visa_photos, visa_passports), 1):
			try:
				await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=photo_id, caption=f"🛂 الشخص {i} - الصورة الشخصية")
				await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=passport_id, caption=f"🛂 الشخص {i} - جواز السفر")
			except Exception as e:
				print(f"❌ خطأ في إرسال الصور: {e}")

	# شريحة انترنيت
	elif choice == "sim":
		keyboard = [
			[InlineKeyboardButton("📲 شريحة الكترونية", callback_data="sim_electronic")],
			[InlineKeyboardButton("💳 شريحة بلاستيك", callback_data="sim_plastic")],
			[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
		]
		reply_markup = InlineKeyboardMarkup(keyboard)
		await query.edit_message_text("📱 اختر نوع الشريحة:", reply_markup=reply_markup)

	elif choice in ["sim_electronic", "sim_plastic"]:
		sim_type = "شريحة الكترونية" if choice == "sim_electronic" else "شريحة بلاستيك"
		context.user_data['sim_type'] = sim_type
		context.user_data['waiting_for'] = "sim_days"
		await query.edit_message_text("📅 أدخل عدد أيام الرحلة:")

	elif choice == "confirm_sim":
		sim_type = context.user_data.get('sim_type', '')
		days = context.user_data.get('sim_days', '')
		quantity = context.user_data.get('sim_quantity', '')
		arrival_date = context.user_data.get('sim_arrival_date', '')
		whatsapp = context.user_data.get('sim_whatsapp', '')
		notes = context.user_data.get('sim_notes', 'لا يوجد')
		
		user_message = f"🎉 تم ارسال طلب الشريحة الى قسم المعاملات ✅\n\nالخدمة: شريحة انترنيت\nنوع الشريحة: {sim_type}\nعدد الأيام: {days}\nعدد الشرائح: {quantity}\nتاريخ الوصول: {arrival_date}\nرقم الواتساب: {whatsapp}\nملاحظات: {notes}\n\n📞 سيتم التواصل معك في أقرب وقت ممكن\n\nلحجز خدمة جديدة اضغط على /start"

		admin_message = f"📱 طلب جديد - شريحة انترنيت\n\n👤 المستخدم: <a href='tg://user?id={query.from_user.id}'>{query.from_user.first_name}</a>\n📱 User ID: {query.from_user.id}\n\n📲 النوع: {sim_type}\n📅 الأيام: {days}\n🔢 الكمية: {quantity}\n📅 الوصول: {arrival_date}\n📱 الواتساب: {whatsapp}\nملاحظات: {notes}"

		await query.edit_message_text(user_message)
		await send_to_admin(context, admin_message)

	# معالجة اختيارات التقويم
	elif choice.startswith("year_"):
		year = int(choice.split("_")[1])
		context.user_data['selected_year'] = year
		await show_month_selection(update, context, year)
	
	elif choice.startswith("month_"):
		month = int(choice.split("_")[1])
		context.user_data['selected_month'] = month
		year = context.user_data.get('selected_year', 2025)
		await show_day_selection(update, context, year, month)
	
	elif choice.startswith("day_"):
		day = int(choice.split("_")[1])
		year = context.user_data.get('selected_year', 2025)
		month = context.user_data.get('selected_month', 1)
		
		# تنسيق التاريخ
		month_names = ["", "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
					   "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
		formatted_date = f"{day} {month_names[month]} {year}"
		
		date_type = context.user_data.get('date_type', '')
		
		if date_type == "hotel_start":
			context.user_data['hotel_start_date'] = formatted_date
			context.user_data['date_type'] = "hotel_end"
			await show_year_selection(update, context, "📅 اختر تاريخ نهاية الحجز:")
		
		elif date_type == "hotel_end":
			context.user_data['hotel_end_date'] = formatted_date
			context.user_data['date_type'] = ""
			
			keyboard = [[InlineKeyboardButton(f"{i} غرفة", callback_data=f"hotel_rooms_{i}")] for i in range(1, 5)]
			keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_hotel_date")])
			reply_markup = InlineKeyboardMarkup(keyboard)
			await query.edit_message_text("🛏 اختر عدد الغرف:", reply_markup=reply_markup)
		
		elif date_type.startswith("event_date_"):
			# استخراج معلومات الفعالية من date_type
			parts = date_type.split("_")
			event_code = parts[2]
			city = parts[3]
		
			# حفظ الفعالية في events_data
			events_data = context.user_data.get('events_data', {})
			if city not in events_data:
				events_data[city] = []
			
			event_names = {
				"husky": "عربة الهاسكي 🐺", "buggy": "البقي العملاق 🚜", "circus": "سيرك موسكو الكبير 🎪",
				"cruise": "الكروز الملكي البانورامي 🛳", "helicopter": "ركوب طائرة الهيليكوبتر 🚁",
				"balloon": "المنطاد في سماء موسكو 🎈", "cable_car": "تل فريك فوق نهر موسكو 🚡", "zipline": "الزيبلاين فوق نهر موسكو 🪂",
				"dream_land": "أرض الأحلام 🏰", "aquarium": "عالم البحار 🐠", "bear": "اللعب مع الدب 🐻",
				"drift": "دريفت سيارات BMW الحديثة 🚗", "karting": "كارتينغ 🏎", "military": "التجربة العسكرية 🎖",
				"paintball": "حرب الألوان PUBG 🔫", "panorama": "بانوراما 360 🏙", 
				"marine_animals": "عالم الحيوانات البحرية 🐬", "deer": "اللعب مع الغزلان 🦌",
				"bunker": "المتحف والملجأ النووي 🚇", "hermitage": "متحف الارميتاج 🏛",
				"river_trip": "رحلة نهرية 🚤"
			}
		
			event_name = event_names.get(event_code, "الفعالية")
			events_data[city].append((event_name, formatted_date))
			context.user_data['events_data'] = events_data
			context.user_data['date_type'] = ""
		
			# العودة إلى قائمة إضافة الفعاليات
			selected_cities = context.user_data.get('selected_cities', [])
		
			keyboard = []
			for city in selected_cities:
				city_name = "موسكو" if city == "moscow" else "بطرسبورغ"
				keyboard.append([InlineKeyboardButton(f"🎪 إضافة فعاليات في {city_name}", callback_data=f"events_add_{city}")])
		
			keyboard.append([InlineKeyboardButton("✅ إنهاء إضافة الفعاليات", callback_data="events_finish_events")])
			keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_events_city_selection")])
	
			reply_markup = InlineKeyboardMarkup(keyboard)
	
			cities_text = ", ".join(["موسكو" if c == "moscow" else "بطرسبورغ" for c in selected_cities])
			await query.edit_message_text(f"✅ تم إضافة {event_name} لـ {formatted_date}\n\n🏙 المدن المختارة: {cities_text}\n\nيمكنك إضافة المزيد من الفعاليات:", reply_markup=reply_markup)
		
		elif date_type == "train_departure_date":
			context.user_data['train_departure_date'] = formatted_date
	
			train_type = context.user_data.get('train_type', '')
			if train_type == "train_round_trip":
				context.user_data['date_type'] = "train_return_date"
				await show_year_selection(update, context, "📅 اختر تاريخ العودة:")
			else:
				context.user_data['date_type'] = ""
				context.user_data['waiting_for'] = "train_whatsapp"
				await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")

		elif date_type == "train_return_date":
			context.user_data['train_return_date'] = formatted_date
			context.user_data['date_type'] = ""
			context.user_data['waiting_for'] = "train_whatsapp"
			await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
		
		elif date_type == "plane_departure_date":
			context.user_data['plane_departure_date'] = formatted_date
	
			plane_type = context.user_data.get('plane_type', '')
			if plane_type == "plane_round_trip":
				context.user_data['date_type'] = "plane_return_date"
				await show_year_selection(update, context, "📅 اختر تاريخ العودة:")
			else:
				context.user_data['date_type'] = ""
				context.user_data['waiting_for'] = "plane_whatsapp"
				await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")

		elif date_type == "plane_return_date":
			context.user_data['plane_return_date'] = formatted_date
			context.user_data['date_type'] = ""
			context.user_data['waiting_for'] = "plane_whatsapp"
			await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")

		elif date_type == "visa_arrival_date":
			context.user_data['visa_arrival_date'] = formatted_date
			context.user_data['date_type'] = ""
			context.user_data['waiting_for'] = "visa_whatsapp"
			await query.edit_message_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")

		elif date_type == "cabin_start":
			context.user_data['cabin_start_date'] = formatted_date
			context.user_data['date_type'] = "cabin_end"
			await show_year_selection(update, context, "📅 اختر تاريخ نهاية الحجز:")

		elif date_type == "cabin_end":
			context.user_data['cabin_end_date'] = formatted_date
			context.user_data['date_type'] = ""
			context.user_data['waiting_for'] = "cabin_people"
			await query.edit_message_text("👥 أدخل عدد الأشخاص:")

		elif date_type.endswith("_arrival_date"):
			service_type = date_type.replace("_arrival_date", "")
			context.user_data[f'{service_type}_arrival_date'] = formatted_date
			context.user_data['date_type'] = ""
			context.user_data['waiting_for'] = f"{service_type}_notes"
			await query.edit_message_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")
	
	# أزرار الرجوع في التقويم
	elif choice == "back_to_year":
		await show_year_selection(update, context, "📅 اختر السنة:")
	
	elif choice.startswith("back_to_months_"):
		year = int(choice.split("_")[3])
		await show_month_selection(update, context, year)
	
	else:
		await query.edit_message_text("❌ أمر غير معروف\nاكتب /start للعودة")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
	user_text = update.message.text
	waiting_for = context.user_data.get('waiting_for', '')
	
	try:
		# معالجة عدد الأشخاص والتذاكر 
		if waiting_for == "tourism_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['tourism_people'] = people
					context.user_data['waiting_for'] = "tourism_whatsapp"
					await update.message.reply_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح بين 1 و 10")
		
		elif waiting_for == "tourism_whatsapp":
			context.user_data['tourism_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "tourism_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "tourism_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "tourism_notes":
			context.user_data['tourism_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "tourism")
	
		elif waiting_for == "hotel_manual_name":
			context.user_data['hotel_name'] = user_text
			context.user_data['date_type'] = "hotel_start"
			context.user_data['waiting_for'] = ""
			await show_year_selection(update, context, "📅 اختر سنة بداية الحجز:")		
	
		elif waiting_for == "hotel_whatsapp":
			context.user_data['hotel_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "hotel_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "hotel_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "hotel_notes":
			context.user_data['hotel_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "hotel")
		
		elif waiting_for == "event_whatsapp":
			context.user_data['event_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "event_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "event_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "event_notes":
			context.user_data['event_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "event")
				
		elif waiting_for == "tours_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['tours_people'] = people
					context.user_data['waiting_for'] = "tours_count"
					await update.message.reply_text("🔄 أدخل عدد الجولات (مدة الجولة 8 ساعات يومياً):")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "tours_count":
			try:
				tours_count = int(user_text)
				if 1 <= tours_count <= 13:
					context.user_data['tours_count'] = tours_count
					context.user_data['waiting_for'] = "tours_whatsapp"
					await update.message.reply_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 13")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "tours_whatsapp":
			context.user_data['tours_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "tours_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "tours_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "tours_notes":
			context.user_data['tours_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "tours")

		elif waiting_for == "train_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['train_people'] = people
					context.user_data['date_type'] = "train_departure_date"
					
					keyboard = [
						[InlineKeyboardButton("2025", callback_data="year_2025")],
						[InlineKeyboardButton("2026", callback_data="year_2026")],
						[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
					]
					reply_markup = InlineKeyboardMarkup(keyboard)
					await update.message.reply_text("📅 اختر تاريخ الذهاب:", reply_markup=reply_markup)
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "tours_whatsapp":
			context.user_data['tours_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "tours_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "tours_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "tours_notes":
			context.user_data['tours_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "tours")

		elif waiting_for == "train_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['train_people'] = people
					context.user_data['date_type'] = "train_departure_date"
					
					keyboard = [
						[InlineKeyboardButton("2025", callback_data="year_2025")],
						[InlineKeyboardButton("2026", callback_data="year_2026")],
						[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
					]
					reply_markup = InlineKeyboardMarkup(keyboard)
					await update.message.reply_text("📅 اختر تاريخ الذهاب:", reply_markup=reply_markup)
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "train_whatsapp":
			context.user_data['train_whatsapp'] = user_text
			context.user_data['waiting_for'] = "train_notes"
			await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "train_notes":
			context.user_data['train_notes'] = user_text
			context.user_data['waiting_for'] = ""
			
			train_type_text = "ذهاب فقط" if context.user_data.get('train_type') == "train_one_way" else "ذهاب وعودة"
			direction = "موسكو الى بطرسبورغ" if context.user_data.get('train_direction') == "train_mos_pet" else "بطرسبورغ الى موسكو"
			people = context.user_data.get('train_people', '')
			departure_date = context.user_data.get('train_departure_date', '')
			return_date = context.user_data.get('train_return_date', '')
			train_whatsapp = context.user_data.get('train_whatsapp', '')
			notes = context.user_data.get('train_notes', 'لا يوجد')
	
			return_text = f"\nتاريخ العودة: {return_date}" if return_date else ""

			keyboard = [
				[InlineKeyboardButton("✅ تأكيد وإرسال", callback_data="confirm_train_final")],
				[InlineKeyboardButton("🔙 إلغاء", callback_data="back_start")]
			]
			reply_markup = InlineKeyboardMarkup(keyboard)

			await update.message.reply_text(
				f"📋 تفاصيل حجز القطار السريع:\n\n"
				f"نوع التذكرة: {train_type_text}\n"
				f"الاتجاه: {direction}\n"
				f"عدد الأشخاص: {people}\n"
				f"رقم الواتساب: {train_whatsapp}\n"
				f"ملاحظات: {notes}\n"
				f"تاريخ الذهاب: {departure_date}{return_text}\n\n"
				f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال",
				reply_markup=reply_markup
			)
		
		elif waiting_for == "plane_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['plane_people'] = people
					context.user_data['date_type'] = "plane_departure_date"
			
					keyboard = [
						[InlineKeyboardButton("2025", callback_data="year_2025")],
						[InlineKeyboardButton("2026", callback_data="year_2026")],
						[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
					]
					reply_markup = InlineKeyboardMarkup(keyboard)
					await update.message.reply_text("📅 اختر تاريخ الذهاب:", reply_markup=reply_markup)
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "plane_whatsapp":
			context.user_data['plane_whatsapp'] = user_text
			context.user_data['waiting_for'] = "plane_notes"
			await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "plane_notes":
			context.user_data['plane_notes'] = user_text
			context.user_data['waiting_for'] = ""
			
			plane_type_text = "ذهاب فقط" if context.user_data.get('plane_type') == "plane_one_way" else "ذهاب وعودة"
		
			# تحويل أسماء المدن للعربية
			city_names = {
				"moscow": "موسكو",
				"petersburg": "بطرسبورغ", 
				"sochi": "سوتشي",
				"murmansk": "مورمانسك"
			}
			
			from_city_en = context.user_data.get('plane_from', '')
			to_city_en = context.user_data.get('plane_to', '')
			from_city = city_names.get(from_city_en, from_city_en)
			to_city = city_names.get(to_city_en, to_city_en)
			
			people = context.user_data.get('plane_people', '')
			departure_date = context.user_data.get('plane_departure_date', '')
			return_date = context.user_data.get('plane_return_date', '')
			plane_whatsapp = context.user_data.get('plane_whatsapp', '')
			notes = context.user_data.get('plane_notes', 'لا يوجد')

			return_text = f"\nتاريخ العودة: {return_date}" if return_date else ""

			keyboard = [
				[InlineKeyboardButton("✅ تأكيد وإرسال", callback_data="confirm_plane_final")],
				[InlineKeyboardButton("🔙 إلغاء", callback_data="back_start")]
			]
			reply_markup = InlineKeyboardMarkup(keyboard)

			await update.message.reply_text(
				f"📋 تفاصيل حجز الطيران:\n\n"
				f"نوع التذكرة: {plane_type_text}\n"
				f"المغادرة من: {from_city}\n"
				f"الوصول الى: {to_city}\n"
				f"عدد الأشخاص: {people}\n"
				f"رقم الواتساب: {plane_whatsapp}\n"
				f"ملاحظات: {notes}\n"
				f"تاريخ الذهاب: {departure_date}{return_text}\n\n"
				f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال",
				reply_markup=reply_markup
			)
		
		elif waiting_for == "visa_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['visa_people'] = people
					context.user_data['current_person'] = 1
					context.user_data['waiting_for'] = "visa_photo_1"
					await update.message.reply_text(f"📸 يرجى إرسال الصورة الشخصية للشخص 1:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "visa_whatsapp":
			context.user_data['visa_whatsapp'] = user_text
			context.user_data['waiting_for'] = "visa_notes"
			await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "visa_notes":
			context.user_data['visa_notes'] = user_text
			context.user_data['waiting_for'] = ""
			
			people = context.user_data.get('visa_people', '')
			arrival_date = context.user_data.get('visa_arrival_date', '')
			visa_whatsapp = context.user_data.get('visa_whatsapp', '')
			notes = context.user_data.get('visa_notes', 'لا يوجد')

			keyboard = [
				[InlineKeyboardButton("✅ تأكيد وإرسال", callback_data="confirm_visa")],
				[InlineKeyboardButton("🔙 إلغاء", callback_data="back_start")]
			]
			reply_markup = InlineKeyboardMarkup(keyboard)

			await update.message.reply_text(
				f"📋 تفاصيل اصدار التأشيرة:\n\n"
				f"عدد الأشخاص: {people}\n"
				f"تاريخ الوصول: {arrival_date}\n"
				f"رقم الواتساب: {visa_whatsapp}\n"
				f"ملاحظات: {notes}\n\n"
				f"⚠ الرجاء مراجعة المعلومات ثم تأكيد الإرسال",
				reply_markup=reply_markup
			)
		
		elif waiting_for == "sim_days":
			try:
				days = int(user_text)
				if 1 <= days <= 30:
					context.user_data['sim_days'] = days
					context.user_data['waiting_for'] = "sim_quantity"
					await update.message.reply_text("🔢 أدخل عدد الشرائح المطلوبة:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 30")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "sim_quantity":
			try:
				quantity = int(user_text)
				if 1 <= quantity <= 10:
					context.user_data['sim_quantity'] = quantity
					context.user_data['waiting_for'] = "sim_whatsapp"
					await update.message.reply_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "sim_whatsapp":
			context.user_data['sim_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "sim_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "sim_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "sim_notes":
			context.user_data['sim_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "sim")

		elif waiting_for == "cabin_people":
			try:
				people = int(user_text)
				if 1 <= people <= 10:
					context.user_data['cabin_people'] = people
					context.user_data['waiting_for'] = "cabin_whatsapp"
					await update.message.reply_text("📱 الرجاء إدخال رقم الواتساب للتواصل:")
				else:
					await update.message.reply_text("❌ الرجاء إدخال رقم بين 1 و 10")
			except ValueError:
				await update.message.reply_text("❌ الرجاء إدخال رقم صحيح")

		elif waiting_for == "cabin_whatsapp":
			context.user_data['cabin_whatsapp'] = user_text
			
			# التحقق من الحاجة لسؤال عن تاريخ الوصول
			if context.user_data.get('should_ask_arrival', False):
				context.user_data['date_type'] = "cabin_arrival_date"
				context.user_data['waiting_for'] = ""
				
				keyboard = [
					[InlineKeyboardButton("2025", callback_data="year_2025")],
					[InlineKeyboardButton("2026", callback_data="year_2026")],
					[InlineKeyboardButton("🔙 رجوع", callback_data="back_start")]
				]
				reply_markup = InlineKeyboardMarkup(keyboard)
				await update.message.reply_text("📅 اختر تاريخ الوصول الى روسيا:", reply_markup=reply_markup)
			else:
				context.user_data['waiting_for'] = "cabin_notes"
				await update.message.reply_text("💬 هل لديك ملاحظات أو إضافات؟ (اكتب 'لا' إذا لم تكن لديك ملاحظات):")

		elif waiting_for == "cabin_notes":
			context.user_data['cabin_notes'] = user_text
			context.user_data['waiting_for'] = ""
			await show_confirmation(update, context, "cabin")

		else:
			await update.message.reply_text("❌ لم أفهم طلبك. الرجاء استخدام الأزرار المتاحة.")

	except Exception as e:
		print(f"❌ خطأ في معالجة الرسالة: {e}")
		await update.message.reply_text("❌ حدث خطأ. الرجاء المحاولة مرة أخرى.")

def main():
	application = Application.builder().token("7553214202:AAH4eYSZyL9vaRqa88UyRZXg3wp2ayPY0kw").build()
	
	application.add_handler(CommandHandler("start", start))
	application.add_handler(CallbackQueryHandler(handle_callback))
	application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
	application.add_handler(MessageHandler(filters.PHOTO, handle_documents))
	
	print("🤖 البوت يعمل...")
	application.run_polling()

if __name__ == "__main__":
	main()
