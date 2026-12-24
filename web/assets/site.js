(function () {
  var I18N = {
    en: {
      "nav.aria": "Main navigation",
      "nav.daily": "Daily",
      "nav.monthly": "Monthly",
      "nav.holidays": "Holidays",
      "nav.muhurtham": "Muhurtham",
      "nav.search": "Search",
      "brand.name": "NaalMani",
      "skip.main": "Skip to main content",
      "zoom.cue": "Tap sheet to zoom",
      "zoom.open": "Zoom",
      "zoom.dialog_aria": "Zoomed calendar sheet",
      "zoom.close_aria": "Close zoomed sheet",
      "zoom.level_1": "1x",
      "zoom.level_175": "1.75x",
      "zoom.level_25": "2.5x",
      "lang.aria": "Language",
      "view.aria": "View",
      "view.daily": "Daily",
      "view.monthly": "Monthly",
      "action.download": "Download",
      "action.print": "Print",
      "action.share": "Share",
      "action.pdf": "Download 2027 PDF (12 Months)",
      "toast.link_copied": "Link copied",
      "nav.prev": "Prev",
      "nav.next": "Next",
      "aria.prev_day": "Previous day",
      "aria.next_day": "Next day",
      "aria.prev_month": "Previous month",
      "aria.next_month": "Next month",
      "aria.day_nav": "Day navigation",
      "aria.month_nav": "Month navigation",
      "label.date": "Date",
      "label.month": "Month",
      "fallback.cue": "Local date is outside 2027 · Showing the nearest day",
      "root.title": "NaalMani",
      "root.subtitle": "2027 Tamil calendar",
      "root.open": "Open",
      "root.noscript": "2027-01-01 day page",
      "notfound.title": "Day not found",
      "notfound.body": "This address is not in the 2027 calendar.",
      "notfound.home": "Home",
      "monthly.landing_title": "Monthly sheets · 2027",
      "monthly.landing_redirect": "Sending you to your month…",
      "monthly.landing_noscript": "Without JavaScript, pick a month:",
      "dir.holidays_title": "Holidays & Festivals · 2027",
      "dir.muhurtham_title": "Subha Muhurtham & Observances · 2027",
      "dir.filter_aria": "Category",
      "dir.filter.all": "All",
      "dir.filter.govt": "Government Holidays",
      "dir.filter.festival": "Festivals",
      "dir.filter.suba_muhurtham": "Subha Muhurtham",
      "dir.filter.amavasai": "Amavasai",
      "dir.filter.pournami": "Pournami",
      "dir.filter.pradosham": "Pradosham",
      "dir.filter.ekadash": "Ekadasi",
      "dir.filter.sashti": "Sashti",
      "dir.filter.chathurthi": "Chathurthi",
      "dir.filter.karthigai": "Karthigai",
      "dir.search_label": "Search",
      "dir.search_aria": "Search observances",
      "dir.search_placeholder_holidays": "Search holidays or festivals…",
      "dir.search_placeholder_muhurtham": "Search month or date…",
      "dir.search_empty": "No matching observances.",
      "search.title": "Search · 2027",
      "search.blurb": "Find holidays, festivals, and Subha Muhurtham dates.",
      "search.label": "Search",
      "search.aria": "Search the 2027 calendar",
      "search.placeholder": "Search festivals, dates, muhurtham…",
      "search.empty": "No matching dates.",
      "search.loading": "Loading search index…",
      "search.results": "{n} results",
      "search.category.holiday": "Holiday",
      "search.category.festival": "Festival",
      "search.category.muhurtham": "Muhurtham",
      "feeds.drawer": "Subscribe to Calendar (.ics)",
      "feeds.title": "Calendar feeds (.ics)",
      "feeds.blurb": "Subscribe in Apple Calendar, Google Calendar, or Outlook.",
      "feeds.all": "All events",
      "feeds.holidays": "Government Holidays",
      "feeds.festivals": "Festivals & Observances",
      "feeds.muhurtham": "Subha Muhurtham",
      "feeds.subscribe": "Subscribe (.ics)",
      "feeds.download": "Download .ics",
      "feeds.copy": "Copy URL",
      "feeds.subscribe_aria": "Subscribe to calendar feed",
      "feeds.download_aria": "Download calendar feed",
      "feeds.copy_aria": "Copy calendar feed URL",
      "month.01": "January 2027",
      "month.02": "February 2027",
      "month.03": "March 2027",
      "month.04": "April 2027",
      "month.05": "May 2027",
      "month.06": "June 2027",
      "month.07": "July 2027",
      "month.08": "August 2027",
      "month.09": "September 2027",
      "month.10": "October 2027",
      "month.11": "November 2027",
      "month.12": "December 2027",
      "install.app": "Install App",
      "install.app_aria": "Install NaalMani app",
      "offline.title": "You are offline",
      "offline.body": "This page is not in your cache. Open a cached view below, or reconnect and try again.",
      "offline.link_today": "Today",
      "offline.link_monthly": "Monthly",
      "offline.link_holidays": "Holidays",
      "offline.link_muhurtham": "Muhurtham",
      "offline.link_search": "Search",
      "footer.aria": "Site footer",
      "footer.about": "About",
      "footer.privacy": "Privacy Policy",
      "footer.contact": "Contact",
      "footer.uyil": "Uyil",
      "footer.github": "GitHub",
      "about.title": "About NaalMani",
      "about.p1": "NaalMani is an open Sivakasi-style Tamil daily tear-off calendar for 2027. It publishes print-quality daily and monthly sheets so families can read panchangam, festivals, and auspicious timings the way a traditional Tamil wall calendar presents them.",
      "about.p2": "A Sivakasi-style Tamil daily tear-off calendar is a ruled day sheet with oversized Gregorian numerals, Tamil year and solar month, thithi and nakshatram notes, Nalla Neram and Raahu Kaalam boxes, and festival marks — meant to be read at a glance and torn off day by day.",
      "about.p3": "For 2027, NaalMani ships one daily WebP sheet for every civil day, twelve monthly wall sheets, a printable twelve-month PDF, and deterministic .ics calendar feeds for government holidays, festivals, Subha Muhurtham, and all events.",
      "about.p4": "Each day is stored as verified JSON under data/2027/ with fields such as Tamil date, summary prose, strip timings, Nalla Neram, Gowri Nalla Neram, Raahu Kaalam, Yemagandam, Kuligai, icons for holidays and festivals, and optional banner notes. Sheets and feeds are generated from that dataset. Verification means the committed day files match the repository tests and chart-audit checks for 2027 — field presence, icon catalog labels, and deterministic rebuilds — not a live scrape on each page view.",
      "about.p5": "NaalMani is open source under the AGPL-3.0-only license. The project lives on GitHub and is published for the Uyil community.",
      "about.link_uyil": "Uyil",
      "about.link_github": "GitHub repository",
      "privacy.title": "Privacy Policy",
      "privacy.effective": "Effective / updated: December 2026",
      "privacy.p1": "This Privacy Policy explains how NaalMani (https://naalmani.uyil.org) handles information when you visit the site.",
      "privacy.ads_heading": "Advertising cookies",
      "privacy.p2": "Third-party vendors, including Google, use cookies to serve ads based on a user's prior visits to this website or other websites.",
      "privacy.p3": "Google's use of advertising cookies enables it and its partners to serve ads based on visits to this site and/or other sites on the Internet.",
      "privacy.p4": "You can opt out of personalized advertising through Google Ads Settings and industry opt-out tools. Learn how Google uses information from sites or apps that use its services.",
      "privacy.link_ads_settings": "Google Ads Settings",
      "privacy.link_ads_settings_alt": "Google Ads Settings (alternate)",
      "privacy.link_aboutads": "AboutAds.info opt-out",
      "privacy.link_partner_sites": "How Google uses information from sites or apps that use our services",
      "privacy.local_heading": "Local browser storage",
      "privacy.p5": "NaalMani does not create user accounts, does not offer sign-ups, and does not collect personal data directly. The site may store your language choice in localStorage under the key naalmani.lang when you use the EN | தமிழ் toggle. If you install the Progressive Web App, a service worker may cache pages and static assets on your device for offline use.",
      "privacy.p6": "Questions about this policy can be sent through the Contact page.",
      "privacy.link_contact": "Contact",
      "contact.title": "Contact",
      "contact.p1": "Use GitHub Issues for data corrections, calendar bugs, feature requests, and sponsorship or advertising inquiries about NaalMani.",
      "contact.link_issues": "GitHub Issues",
      "contact.link_repo": "GitHub repository",
      "contact.link_uyil": "Uyil",
      "contact.email_blurb": "You can also reach the maintainer by email.",
      "contact.p2": "Prefer GitHub Issues so corrections stay public and searchable. A public email appears here only when the site owner has configured one.",
      "day.details_title": "Day details",
      "day.lede_prefix": "NaalMani day sheet for",
      "day.lede_tamil": "Tamil",
      "day.lede_observances": "Observances include",
      "day.summary_heading": "Panchangam notes",
      "day.quote_heading": "Quote",
      "day.label.gregorian": "Gregorian date",
      "day.label.weekday": "Weekday",
      "day.label.month_ta": "Gregorian month (Tamil)",
      "day.label.tamil_year": "Tamil year",
      "day.label.tamil_date": "Tamil date",
      "day.label.hijri": "Hijri date",
      "day.label.sunrise": "Sunrise",
      "day.label.lagna": "Lagna",
      "day.label.thithi": "Thithi",
      "day.label.nakshatram": "Nakshatram",
      "day.label.yogam": "Yogam",
      "day.label.karanam": "Karanam",
      "day.label.nalla_neram": "Nalla Neram",
      "day.label.gowri_nalla_neram": "Gowri Nalla Neram",
      "day.label.raahu_kaalam": "Raahu Kaalam",
      "day.label.yemagandam": "Yemagandam",
      "day.label.kuligai": "Kuligai",
      "day.label.soolam": "Soolam",
      "day.label.parigaram": "Parigaram",
      "day.label.chandirashtamam": "Chandirashtamam",
      "day.label.note": "Note",
      "day.label.festivals": "Festivals & observances",
      "day.label.banner_notes": "Muhurtham / banner notes",
      "monthly.intro": "Browse the twelve 2027 monthly wall sheets. Pick a month to open the printable Sivakasi-style grid, download the WebP, or fetch the full-year PDF.",
      "monthly.month_intro": "This monthly sheet shows the Sun–Sat grid for the selected month with festival marks and a footer digest. Use Previous / Next or the month picker to move around 2027.",
      "dir.holidays_intro": "Scan 2027 government holidays and festivals derived from verified day JSON. Search or filter by category, then open a day sheet or subscribe to calendar feeds.",
      "dir.muhurtham_intro": "Find Subha Muhurtham and key viratham dates for 2027. Search by month or date, filter by observance type, and subscribe to the muhurtham feed when you want reminders.",
      "search.intro": "Search across 2027 holidays, festivals, and Subha Muhurtham dates. Type a Tamil name, English keyword, or date fragment to jump straight to a day sheet.",
      "contact.email_aria": "Email the maintainer"
    },
    ta: {
      "nav.aria": "முதன்மை வழிசெலுத்தல்",
      "nav.daily": "தினசரி",
      "nav.monthly": "மாதாந்திரம்",
      "nav.holidays": "விடுமுறைகள்",
      "nav.muhurtham": "முகூர்த்தம்",
      "nav.search": "தேடல்",
      "brand.name": "நாள்மணி",
      "skip.main": "முதன்மை உள்ளடக்கத்திற்குச் செல்",
      "zoom.cue": "பெரிதாக்க தாளைத் தட்டவும்",
      "zoom.open": "பெரிதாக்கு",
      "zoom.dialog_aria": "பெரிதாக்கப்பட்ட நாட்காட்டித் தாள்",
      "zoom.close_aria": "பெரிதாக்கலை மூடு",
      "zoom.level_1": "1x",
      "zoom.level_175": "1.75x",
      "zoom.level_25": "2.5x",
      "lang.aria": "மொழி",
      "view.aria": "காட்சி",
      "view.daily": "தினசரி",
      "view.monthly": "மாதாந்திரம்",
      "action.download": "பதிவிறக்கு",
      "action.print": "அச்சிடு",
      "action.share": "பகிர்",
      "action.pdf": "2027 PDF பதிவிறக்கு (12 மாதங்கள்)",
      "toast.link_copied": "இணைப்பு நகலெடுக்கப்பட்டது",
      "nav.prev": "முன்",
      "nav.next": "பின்",
      "aria.prev_day": "முந்தைய நாள்",
      "aria.next_day": "அடுத்த நாள்",
      "aria.prev_month": "முந்தைய மாதம்",
      "aria.next_month": "அடுத்த மாதம்",
      "aria.day_nav": "நாள் வழிசெலுத்தல்",
      "aria.month_nav": "மாத வழிசெலுத்தல்",
      "label.date": "தேதி",
      "label.month": "மாதம்",
      "fallback.cue": "உள்ளூர் தேதி 2027-க்கு வெளியே உள்ளது · அருகிலுள்ள நாள் காட்டப்படுகிறது",
      "root.title": "நாள்மணி",
      "root.subtitle": "2027 தமிழ் நாட்காட்டி",
      "root.open": "தொடங்க",
      "root.noscript": "2027-01-01 நாள் பக்கம்",
      "notfound.title": "நாள் கிடைக்கவில்லை",
      "notfound.body": "2027 நாட்காட்டியில் இந்த முகவரி இல்லை.",
      "notfound.home": "முகப்பு",
      "monthly.landing_title": "மாதாந்திர தாள்கள் · 2027",
      "monthly.landing_redirect": "உங்கள் மாதத்திற்கு அனுப்பப்படுகிறது…",
      "monthly.landing_noscript": "JavaScript இல்லாமல் ஒரு மாதத்தைத் தேர்ந்தெடுக்கவும்:",
      "dir.holidays_title": "விடுமுறைகள் & பண்டிகைகள் · 2027",
      "dir.muhurtham_title": "சுபமுகூர்த்தம் & விரதங்கள் · 2027",
      "dir.filter_aria": "வகை",
      "dir.filter.all": "அனைத்தும்",
      "dir.filter.govt": "அரசு விடுமுறை",
      "dir.filter.festival": "பண்டிகைகள்",
      "dir.filter.suba_muhurtham": "சுபமுகூர்த்தம்",
      "dir.filter.amavasai": "அமாவாசை",
      "dir.filter.pournami": "பௌர்ணமி",
      "dir.filter.pradosham": "பிரதோஷம்",
      "dir.filter.ekadash": "ஏகாதசி",
      "dir.filter.sashti": "சஷ்டி",
      "dir.filter.chathurthi": "சதுர்த்தி",
      "dir.filter.karthigai": "கார்த்திகை",
      "dir.search_label": "தேடல்",
      "dir.search_aria": "விரதங்களைத் தேடு",
      "dir.search_placeholder_holidays": "விடுமுறை அல்லது பண்டிகை தேடு…",
      "dir.search_placeholder_muhurtham": "மாதம் அல்லது தேதி தேடு…",
      "dir.search_empty": "பொருத்தமான விரதங்கள் இல்லை.",
      "search.title": "தேடல் · 2027",
      "search.blurb": "விடுமுறைகள், பண்டிகைகள் மற்றும் சுபமுகூர்த்த நாட்களைக் கண்டறியவும்.",
      "search.label": "தேடல்",
      "search.aria": "2027 நாட்காட்டியைத் தேடு",
      "search.placeholder": "பண்டிகை, தேதி, முகூர்த்தம் தேடு…",
      "search.empty": "பொருத்தமான தேதிகள் இல்லை.",
      "search.loading": "தேடல் அட்டவணை ஏற்றப்படுகிறது…",
      "search.results": "{n} முடிவுகள்",
      "search.category.holiday": "விடுமுறை",
      "search.category.festival": "பண்டிகை",
      "search.category.muhurtham": "முகூர்த்தம்",
      "feeds.drawer": "நாட்காட்டி சந்தா (.ics)",
      "feeds.title": "நாட்காட்டி ஊட்டங்கள் (.ics)",
      "feeds.blurb": "Apple Calendar, Google Calendar அல்லது Outlook-இல் சந்தா செய்யவும்.",
      "feeds.all": "அனைத்து நிகழ்வுகள்",
      "feeds.holidays": "அரசு விடுமுறை",
      "feeds.festivals": "பண்டிகைகள் & விரதங்கள்",
      "feeds.muhurtham": "சுபமுகூர்த்தம்",
      "feeds.subscribe": "சந்தா (.ics)",
      "feeds.download": ".ics பதிவிறக்கு",
      "feeds.copy": "URL நகலெடு",
      "feeds.subscribe_aria": "நாட்காட்டி ஊட்டத்திற்கு சந்தா",
      "feeds.download_aria": "நாட்காட்டி ஊட்டத்தைப் பதிவிறக்கு",
      "feeds.copy_aria": "நாட்காட்டி ஊட்ட URL-ஐ நகலெடு",
      "month.01": "ஜனவரி 2027",
      "month.02": "பிப்ரவரி 2027",
      "month.03": "மார்ச் 2027",
      "month.04": "ஏப்ரல் 2027",
      "month.05": "மே 2027",
      "month.06": "ஜூன் 2027",
      "month.07": "ஜூலை 2027",
      "month.08": "ஆகஸ்ட் 2027",
      "month.09": "செப்டம்பர் 2027",
      "month.10": "அக்டோபர் 2027",
      "month.11": "நவம்பர் 2027",
      "month.12": "டிசம்பர் 2027",
      "install.app": "நிறுவு",
      "install.app_aria": "நாள்மணி செயலியை நிறுவு",
      "offline.title": "நீங்கள் ஆஃப்லைனில் உள்ளீர்கள்",
      "offline.body": "இந்தப் பக்கம் தற்காலிக சேமிப்பில் இல்லை. கீழுள்ள சேமிக்கப்பட்ட காட்சியைத் திறக்கவும், அல்லது இணைப்பை மீண்டும் முயலவும்.",
      "offline.link_today": "இன்று",
      "offline.link_monthly": "மாதாந்திரம்",
      "offline.link_holidays": "விடுமுறைகள்",
      "offline.link_muhurtham": "முகூர்த்தம்",
      "offline.link_search": "தேடல்",
      "footer.aria": "தள அடிக்குறிப்பு",
      "footer.about": "எங்களைப் பற்றி",
      "footer.privacy": "தனியுரிமைக் கொள்கை",
      "footer.contact": "தொடர்பு",
      "footer.uyil": "உயில்",
      "footer.github": "GitHub",
      "about.title": "நாள்மணி பற்றி",
      "about.p1": "நாள்மணி என்பது 2027-க்கான திறந்த சிவகாசி பாணி தமிழ் தினசரி கிழித்துப் பயன்படுத்தும் நாட்காட்டி. குடும்பங்கள் பாரம்பரிய தமிழ் சுவர் நாட்காட்டியைப் போல பஞ்சாங்கம், பண்டிகைகள், சுபநேரங்களை அச்சிடும் தரமான தினசரி மற்றும் மாதாந்திர தாள்களில் படிக்க இதை வெளியிடுகிறோம்.",
      "about.p2": "சிவகாசி பாணி தமிழ் தினசரி கிழித்துப் பயன்படுத்தும் நாட்காட்டி என்பது பெரிய கிரெகொரியன் எண்கள், தமிழ் ஆண்டு மற்றும் சூரிய மாதம், திதி மற்றும் நட்சத்திர குறிப்புகள், நல்ல நேரம் மற்றும் ராகுகாலம் பெட்டிகள், பண்டிகை அடையாளங்கள் கொண்ட வரிசைப்பட்ட நாள் தாள் — ஒரே பார்வையில் படித்து நாள்தோறும் கிழிக்க வடிவமைக்கப்பட்டது.",
      "about.p3": "2027-க்கு நாள்மணி ஒவ்வொரு நாளுக்கும் ஒரு தினசரி WebP தாள், பன்னிரண்டு மாதாந்திர சுவர் தாள்கள், அச்சிடக்கூடிய பன்னிரண்டு மாத PDF, மற்றும் அரசு விடுமுறை, பண்டிகைகள், சுபமுகூர்த்தம், அனைத்து நிகழ்வுகளுக்கான .ics ஊட்டங்களை வழங்குகிறது.",
      "about.p4": "ஒவ்வொரு நாளும் data/2027/ கீழ் சரிபார்க்கப்பட்ட JSON ஆக சேமிக்கப்படுகிறது — தமிழ் தேதி, சுருக்க உரை, நேர பட்டி, நல்ல நேரம், கௌரி நல்ல நேரம், ராகுகாலம், எமகண்டம், குளிகை, விடுமுறை/பண்டிகை ஐகான்கள், விருப்ப பதாகை குறிப்புகள். தாள்களும் ஊட்டங்களும் அந்த தரவிலிருந்து உருவாக்கப்படுகின்றன. சரிபார்ப்பு என்பது 2027-க்கான களஞ்சிய சோதனைகள் மற்றும் விளக்கப்பட தணிக்கைகளுடன் பொருந்தும் committed நாள் கோப்புகள் — புல இருப்பும், ஐகான் பட்டியல் பெயர்களும், deterministic மறுஉருவாக்கங்களும் — ஒவ்வொரு பக்கப் பார்வையிலும் நேரடி scrape அல்ல.",
      "about.p5": "நாள்மணி AGPL-3.0-only உரிமத்தின் கீழ் திறந்த மூலமாகும். திட்டம் GitHub-இல் உள்ளது மற்றும் உயில் சமூகத்திற்காக வெளியிடப்படுகிறது.",
      "about.link_uyil": "உயில்",
      "about.link_github": "GitHub களஞ்சியம்",
      "privacy.title": "தனியுரிமைக் கொள்கை",
      "privacy.effective": "நடைமுறை / புதுப்பிப்பு: டிசம்பர் 2026",
      "privacy.p1": "இந்த தனியுரிமைக் கொள்கை https://naalmani.uyil.org தளத்தைப் பார்வையிடும்போது நாள்மணி தகவலை எவ்வாறு கையாளுகிறது என்பதை விளக்குகிறது.",
      "privacy.ads_heading": "விளம்பர குக்கீகள்",
      "privacy.p2": "Google உள்ளிட்ட மூன்றாம் தரப்பு விற்பனையாளர்கள், இந்த இணையதளத்திற்கோ அல்லது பிற இணையதளங்களுக்கோ பயனர் முன்பு சென்றதை அடிப்படையாகக் கொண்டு விளம்பரங்களை வழங்க குக்கீகளைப் பயன்படுத்துகின்றனர்.",
      "privacy.p3": "Google விளம்பர குக்கீகளைப் பயன்படுத்துவதால், இந்த தளத்திற்கும்/அல்லது இணையத்திலுள்ள பிற தளங்களுக்கும் சென்றதை அடிப்படையாகக் கொண்டு அதற்கும் அதன் பங்குதாரர்களுக்கும் விளம்பரங்களை வழங்க முடிகிறது.",
      "privacy.p4": "Google Ads அமைப்புகள் மற்றும் தொழில் தேர்வுநீக்கக் கருவிகள் வழியாக தனிப்பயன் விளம்பரத்திலிருந்து விலகலாம். Google தன் சேவைகளைப் பயன்படுத்தும் தளங்கள் அல்லது செயலிகளிலிருந்து தகவலை எவ்வாறு பயன்படுத்துகிறது என்பதையும் அறியலாம்.",
      "privacy.link_ads_settings": "Google Ads அமைப்புகள்",
      "privacy.link_ads_settings_alt": "Google Ads அமைப்புகள் (மாற்று)",
      "privacy.link_aboutads": "AboutAds.info தேர்வுநீக்கம்",
      "privacy.link_partner_sites": "Google தன் சேவைகளைப் பயன்படுத்தும் தளங்கள் அல்லது செயலிகளிலிருந்து தகவலை எவ்வாறு பயன்படுத்துகிறது",
      "privacy.local_heading": "உள்ளூர் உலாவி சேமிப்பு",
      "privacy.p5": "நாள்மணி பயனர் கணக்குகளை உருவாக்குவதில்லை, பதிவுகளை வழங்குவதில்லை, நேரடியாக தனிப்பட்ட தரவை சேகரிப்பதில்லை. EN | தமிழ் மாற்றியைப் பயன்படுத்தும்போது naalmani.lang என்ற திறப்பில் localStorage-இல் மொழி விருப்பத்தை சேமிக்கலாம். Progressive Web App-ஐ நிறுவினால், ஆஃப்லைன் பயன்பாட்டிற்கு சேவை பணியாளர் உங்கள் சாதனத்தில் பக்கங்களையும் நிலையான சொத்துகளையும் தற்காலிகமாக சேமிக்கலாம்.",
      "privacy.p6": "இந்தக் கொள்கை குறித்த கேள்விகளை தொடர்பு பக்கம் வழியாக அனுப்பலாம்.",
      "privacy.link_contact": "தொடர்பு",
      "contact.title": "தொடர்பு",
      "contact.p1": "தரவு திருத்தங்கள், நாட்காட்டி பிழைகள், அம்சக் கோரிக்கைகள், மற்றும் நாள்மணி பற்றிய ஆதரவு அல்லது விளம்பர விசாரணைகளுக்கு GitHub Issues-ஐப் பயன்படுத்தவும்.",
      "contact.link_issues": "GitHub Issues",
      "contact.link_repo": "GitHub களஞ்சியம்",
      "contact.link_uyil": "உயில்",
      "contact.email_blurb": "பராமரிப்பாளரை மின்னஞ்சல் வழியாகவும் தொடர்பு கொள்ளலாம்.",
      "contact.p2": "திருத்தங்கள் பொதுவாகவும் தேடக்கூடியதாகவும் இருக்க GitHub Issues-ஐ விரும்புங்கள். தள உரிமையாளர் அமைத்திருந்தால் மட்டுமே பொது மின்னஞ்சல் இங்கே தோன்றும்.",
      "day.details_title": "நாள் விவரங்கள்",
      "day.lede_prefix": "நாள்மணி நாள் தாள்",
      "day.lede_tamil": "தமிழ்",
      "day.lede_observances": "விரதங்கள் / பண்டிகைகள்",
      "day.summary_heading": "பஞ்சாங்கக் குறிப்புகள்",
      "day.quote_heading": "மேற்கோள்",
      "day.label.gregorian": "கிரெகொரியன் தேதி",
      "day.label.weekday": "கிழமை",
      "day.label.month_ta": "கிரெகொரியன் மாதம் (தமிழ்)",
      "day.label.tamil_year": "தமிழ் ஆண்டு",
      "day.label.tamil_date": "தமிழ் தேதி",
      "day.label.hijri": "ஹிஜ்ரி தேதி",
      "day.label.sunrise": "சூரிய உதயம்",
      "day.label.lagna": "லக்னம்",
      "day.label.thithi": "திதி",
      "day.label.nakshatram": "நட்சத்திரம்",
      "day.label.yogam": "யோகம்",
      "day.label.karanam": "கரணம்",
      "day.label.nalla_neram": "நல்ல நேரம்",
      "day.label.gowri_nalla_neram": "கௌரி நல்ல நேரம்",
      "day.label.raahu_kaalam": "ராகுகாலம்",
      "day.label.yemagandam": "எமகண்டம்",
      "day.label.kuligai": "குளிகை",
      "day.label.soolam": "சூலம்",
      "day.label.parigaram": "பரிகாரம்",
      "day.label.chandirashtamam": "சந்திராஷ்டமம்",
      "day.label.note": "குறிப்பு",
      "day.label.festivals": "பண்டிகைகள் & விரதங்கள்",
      "day.label.banner_notes": "முகூர்த்தம் / பதாகை குறிப்புகள்",
      "monthly.intro": "2027-இன் பன்னிரண்டு மாதாந்திர சுவர் தாள்களை உலாவுங்கள். அச்சிடும் சிவகாசி பாணி கட்டத்தைத் திறக்க ஒரு மாதத்தைத் தேர்ந்தெடுக்கவும், WebP பதிவிறக்கவும், அல்லது முழு ஆண்டு PDF-ஐப் பெறவும்.",
      "monthly.month_intro": "இந்த மாதாந்திர தாள் தேர்ந்தெடுத்த மாதத்தின் ஞாயிறு–சனி கட்டத்தையும் பண்டிகை அடையாளங்களையும் அடிக்குறிப்பு தொகுப்பையும் காட்டுகிறது. 2027-இல் நகர Previous / Next அல்லது மாத தேர்வியைப் பயன்படுத்தவும்.",
      "dir.holidays_intro": "சரிபார்க்கப்பட்ட நாள் JSON-இலிருந்து பெறப்பட்ட 2027 அரசு விடுமுறைகளையும் பண்டிகைகளையும் பாருங்கள். தேடவும், வகையால் வடிகட்டவும், பிறகு நாள் தாளைத் திறக்கவும் அல்லது நாட்காட்டி ஊட்டங்களுக்குச் சந்தா செய்யவும்.",
      "dir.muhurtham_intro": "2027-க்கான சுபமுகூர்த்தம் மற்றும் முக்கிய விரத நாட்களைக் கண்டறியுங்கள். மாதம் அல்லது தேதியால் தேடவும், விரத வகையால் வடிகட்டவும், நினைவூட்டல்களுக்கு முகூர்த்தம் ஊட்டத்திற்குச் சந்தா செய்யவும்.",
      "search.intro": "2027 விடுமுறைகள், பண்டிகைகள், சுபமுகூர்த்த தேதிகள் முழுவதும் தேடுங்கள். தமிழ் பெயர், ஆங்கிலச் சொல், அல்லது தேதி துண்டை உள்ளிட்டு நேரடியாக நாள் தாளுக்குச் செல்லுங்கள்.",
      "contact.email_aria": "பராமரிப்பாளருக்கு மின்னஞ்சல் அனுப்பு"
    }
  };

  var LANG_KEY = "naalmani.lang";
  var params = new URLSearchParams(window.location.search);

  function normalizeLang(value) {
    return value === "ta" || value === "en" ? value : null;
  }

  function resolveLang() {
    var fromQuery = normalizeLang(params.get("lang"));
    if (fromQuery) return fromQuery;
    try {
      var stored = normalizeLang(window.localStorage.getItem(LANG_KEY));
      if (stored) return stored;
    } catch (err) {}
    return "en";
  }

  function persistLang(lang) {
    try {
      window.localStorage.setItem(LANG_KEY, lang);
    } catch (err) {}
  }

  function applyLang(lang, persist) {
    var next = normalizeLang(lang) || "en";
    var dict = I18N[next] || I18N.en;
    document.documentElement.lang = next;
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.textContent = dict[key];
      }
    });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-aria");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("aria-label", dict[key]);
      }
    });
    document.querySelectorAll("[data-i18n-title]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-title");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("title", dict[key]);
      }
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      var key = el.getAttribute("data-i18n-placeholder");
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) {
        el.setAttribute("placeholder", dict[key]);
      }
    });
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      var pressed = btn.getAttribute("data-lang") === next;
      btn.setAttribute("aria-pressed", pressed ? "true" : "false");
    });
    if (persist) {
      persistLang(next);
    }
    return next;
  }

  var queryLang = normalizeLang(params.get("lang"));
  applyLang(resolveLang(), !queryLang);

  document.querySelectorAll("[data-lang]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      applyLang(btn.getAttribute("data-lang"), true);
    });
  });

  var page = document.querySelector("[data-page]");
  var cue = document.querySelector("[data-fallback-cue]");
  if (cue && params.get("fallback") === "1") {
    cue.classList.add("is-visible");
  }

  var MONTHS = [
    "2027-01","2027-02","2027-03","2027-04","2027-05","2027-06",
    "2027-07","2027-08","2027-09","2027-10","2027-11","2027-12"
  ];

  function monthFromDate(iso) {
    return iso && iso.length >= 7 ? iso.slice(0, 7) : "2027-01";
  }

  function setDailyImage() {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", page.getAttribute("data-daily-src") || "");
    img.setAttribute("width", page.getAttribute("data-daily-width") || "");
    img.setAttribute("height", page.getAttribute("data-daily-height") || "");
    img.setAttribute("alt", page.getAttribute("data-daily-alt") || "");
    var iso = page.getAttribute("data-date") || "";
    var download = document.querySelector("[data-sheet-download]");
    if (download && iso) {
      download.setAttribute("href", "/images/" + iso + ".webp");
      download.setAttribute("download", "naalmani-" + iso + ".webp");
    }
    page.setAttribute("data-print", "portrait");
  }

  function setMonthlyImage(month) {
    if (!page) return;
    var img = page.querySelector("[data-sheet-image]");
    if (!img) return;
    img.setAttribute("src", "/monthly/" + month + ".webp");
    img.setAttribute("width", page.getAttribute("data-monthly-width") || "");
    img.setAttribute("height", page.getAttribute("data-monthly-height") || "");
    img.setAttribute("alt", "நாள்மணி மாதாந்திர தாள் — " + month);
  }

  function syncMonthControls(month) {
    var picker = document.querySelector("[data-month-picker]");
    if (picker) picker.value = month;
    var idx = MONTHS.indexOf(month);
    var prev = document.querySelector("[data-month-prev]");
    var next = document.querySelector("[data-month-next]");
    if (prev) {
      if (idx > 0) {
        prev.setAttribute("href", "#monthly/" + MONTHS[idx - 1]);
        prev.removeAttribute("aria-disabled");
        prev.classList.remove("nav-disabled");
        prev.classList.add("nav-link");
      } else {
        prev.removeAttribute("href");
        prev.setAttribute("aria-disabled", "true");
        prev.classList.add("nav-disabled");
        prev.classList.remove("nav-link");
      }
    }
    if (next) {
      if (idx >= 0 && idx < MONTHS.length - 1) {
        next.setAttribute("href", "#monthly/" + MONTHS[idx + 1]);
        next.removeAttribute("aria-disabled");
        next.classList.remove("nav-disabled");
        next.classList.add("nav-link");
      } else {
        next.removeAttribute("href");
        next.setAttribute("aria-disabled", "true");
        next.classList.add("nav-disabled");
        next.classList.remove("nav-link");
      }
    }
    var download = document.querySelector("[data-sheet-download]");
    if (download) {
      download.setAttribute("href", "/monthly/" + month + ".webp");
      download.setAttribute("download", "naalmani-" + month + ".webp");
    }
    if (page) page.setAttribute("data-print", "landscape");
  }

  function setView(view, month) {
    if (!page) return;
    var nextView = view === "monthly" ? "monthly" : "daily";
    var nextMonth = month || page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
    if (MONTHS.indexOf(nextMonth) < 0) nextMonth = "2027-01";
    page.setAttribute("data-view", nextView);
    page.setAttribute("data-month", nextMonth);
    var dailyBtn = document.querySelector('[data-view-btn="daily"]');
    var monthlyBtn = document.querySelector('[data-view-btn="monthly"]');
    if (dailyBtn) dailyBtn.classList.toggle("is-active", nextView === "daily");
    if (monthlyBtn) monthlyBtn.classList.toggle("is-active", nextView === "monthly");
    if (nextView === "monthly") {
      setMonthlyImage(nextMonth);
      syncMonthControls(nextMonth);
    } else {
      setDailyImage();
    }
  }

  function applyLocation() {
    var hash = window.location.hash || "";
    var match = hash.match(/^#monthly\\/(2027-(?:0[1-9]|1[0-2]))$/);
    if (match) {
      setView("monthly", match[1]);
      return;
    }
    if (params.get("view") === "monthly") {
      var qMonth = params.get("month") || monthFromDate(page && page.getAttribute("data-date"));
      setView("monthly", qMonth);
      return;
    }
    var initialView = page ? page.getAttribute("data-view") : "";
    if (initialView === "monthly") {
      setView("monthly", page.getAttribute("data-month"));
      return;
    }
    setView("daily");
  }

  document.querySelectorAll("[data-view-btn]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      var view = btn.getAttribute("data-view-btn");
      if (view === "monthly") {
        var month = page.getAttribute("data-month") || monthFromDate(page.getAttribute("data-date"));
        history.replaceState(null, "", "#monthly/" + month);
        setView("monthly", month);
      } else {
        history.replaceState(null, "", window.location.pathname + window.location.search);
        setView("daily");
      }
    });
  });

  var picker = document.querySelector("[data-date-picker]");
  if (picker) {
    picker.addEventListener("change", function () {
      var value = picker.value;
      if (!value) return;
      if (value < picker.min || value > picker.max) return;
      window.location.href = "/" + value + "/";
    });
  }

  var monthPicker = document.querySelector("[data-month-picker]");
  if (monthPicker) {
    monthPicker.addEventListener("change", function () {
      var value = monthPicker.value;
      if (MONTHS.indexOf(value) < 0) return;
      history.replaceState(null, "", "#monthly/" + value);
      setView("monthly", value);
    });
  }

  document.querySelectorAll("[data-month-prev], [data-month-next]").forEach(function (link) {
    link.addEventListener("click", function (event) {
      var href = link.getAttribute("href") || "";
      var match = href.match(/^#monthly\\/(2027-(?:0[1-9]|1[0-2]))$/);
      if (!match) return;
      event.preventDefault();
      history.replaceState(null, "", href);
      setView("monthly", match[1]);
    });
  });

  var printBtn = document.querySelector("[data-sheet-print]");
  if (printBtn) {
    printBtn.addEventListener("click", function (event) {
      event.preventDefault();
      window.print();
    });
  }

  function showShareToast() {
    var toast = document.querySelector("[data-share-toast]");
    if (!toast) return;
    toast.classList.add("is-visible");
    window.setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 1800);
  }

  function copyText(url) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(url).then(showShareToast);
    }
    return new Promise(function (resolve, reject) {
      var input = document.createElement("input");
      input.value = url;
      document.body.appendChild(input);
      input.select();
      try {
        document.execCommand("copy");
        showShareToast();
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(input);
      }
    });
  }

  function copyPageLink() {
    return copyText(window.location.href);
  }

  var shareBtn = document.querySelector("[data-sheet-share]");
  if (shareBtn) {
    shareBtn.addEventListener("click", function (event) {
      event.preventDefault();
      var title = document.title || "நாள்மணி";
      var url = window.location.href;
      if (navigator.share) {
        navigator.share({ title: title, url: url }).catch(function () {
          copyPageLink();
        });
      } else {
        copyPageLink();
      }
    });
  }

  document.querySelectorAll("[data-ics-copy]").forEach(function (btn) {
    btn.addEventListener("click", function (event) {
      event.preventDefault();
      var feedUrl = btn.getAttribute("data-ics-url") || "";
      if (feedUrl) {
        copyText(feedUrl);
      }
    });
  });

  function normalizeSearchQuery(value) {
    return (value || "").trim();
  }

  function haystackMatches(haystack, query) {
    if (!query) return true;
    if (haystack.indexOf(query) !== -1) return true;
    return haystack.toLowerCase().indexOf(query.toLowerCase()) !== -1;
  }

  function entryMatchesQuery(entry, query) {
    if (!query) return true;
    var haystack = entry.getAttribute("data-search") || "";
    return haystackMatches(haystack, query);
  }

  function applyDirectoryFilters() {
    var dirPage = document.querySelector("[data-dir]");
    if (!dirPage) return;
    var active = document.querySelector("[data-dir-filter].is-active");
    var kind = (active && active.getAttribute("data-dir-filter")) || "all";
    var input = document.querySelector("[data-dir-search]");
    var query = normalizeSearchQuery(input && input.value);
    var visible = 0;
    document.querySelectorAll(".dir-entry").forEach(function (entry) {
      var entryKind = entry.getAttribute("data-kind") || "";
      var kindOk = kind === "all" || entryKind === kind;
      var queryOk = entryMatchesQuery(entry, query);
      var show = kindOk && queryOk;
      entry.classList.toggle("is-hidden", !show);
      if (show) visible += 1;
    });
    document.querySelectorAll(".dir-month-block").forEach(function (block) {
      var any = false;
      block.querySelectorAll(".dir-entry").forEach(function (entry) {
        if (!entry.classList.contains("is-hidden")) any = true;
      });
      block.classList.toggle("is-hidden", !any);
    });
    var empty = document.querySelector("[data-dir-search-empty]");
    if (empty) {
      empty.hidden = visible !== 0;
    }
  }

  document.querySelectorAll("[data-dir-filter]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      document.querySelectorAll("[data-dir-filter]").forEach(function (other) {
        other.classList.toggle("is-active", other === btn);
      });
      applyDirectoryFilters();
    });
  });

  var dirSearch = document.querySelector("[data-dir-search]");
  if (dirSearch) {
    dirSearch.addEventListener("input", applyDirectoryFilters);
  }

  function categoryLabel(category, dict) {
    var key = "search.category." + category;
    if (dict && Object.prototype.hasOwnProperty.call(dict, key)) {
      return dict[key];
    }
    return category;
  }

  function formatSearchDate(entry, lang, dict) {
    var iso = entry.iso || "";
    if (lang === "ta" && /^\\d{4}-\\d{2}-\\d{2}$/.test(iso)) {
      var parts = iso.split("-");
      var monthKey = "month." + parts[1];
      var monthLabel = (dict[monthKey] || "").replace(/\\s*2027\\s*$/, "").trim();
      if (monthLabel) {
        return String(Number(parts[2])) + " " + monthLabel + " " + parts[0];
      }
    }
    return entry.date_en || iso || "";
  }

  function renderSearchResults(entries, query, mount, emptyEl, countEl, dict) {
    if (!mount) return;
    mount.innerHTML = "";
    var needle = normalizeSearchQuery(query);
    var matches = [];
    var lang = document.documentElement.lang || "en";
    entries.forEach(function (entry) {
      var haystack = (entry.keywords || []).join(" ");
      var ok = !needle ||
        haystackMatches(haystack, needle) ||
        haystackMatches(entry.title_ta || "", needle) ||
        haystackMatches(entry.date_en || "", needle) ||
        haystackMatches(entry.iso || "", needle);
      if (ok) matches.push(entry);
    });
    if (emptyEl) emptyEl.hidden = matches.length !== 0;
    if (countEl) {
      var template = (dict && dict["search.results"]) || "{n} results";
      countEl.hidden = false;
      countEl.textContent = template.replace("{n}", String(matches.length));
    }
    matches.forEach(function (entry) {
      var card = document.createElement("a");
      card.className = "search-result";
      var href = entry.href || "";
      if (!/^\\/\\d{4}-\\d{2}-\\d{2}\\/$/.test(href)) {
        href = entry.iso && /^\\d{4}-\\d{2}-\\d{2}$/.test(entry.iso)
          ? ("/" + entry.iso + "/")
          : "/";
      }
      card.href = href;
      var title = document.createElement("span");
      title.className = "search-result-title";
      title.textContent = entry.title_ta || "";
      var meta = document.createElement("span");
      meta.className = "search-result-meta";
      meta.textContent = formatSearchDate(entry, lang, dict) +
        " · " + categoryLabel(entry.category || "", dict);
      card.appendChild(title);
      card.appendChild(meta);
      if (entry.details) {
        var details = document.createElement("span");
        details.className = "search-result-details";
        details.textContent = entry.details;
        card.appendChild(details);
      }
      mount.appendChild(card);
    });
  }

  var searchPage = document.querySelector("[data-search-page]");
  if (searchPage) {
    var searchInput = searchPage.querySelector("[data-site-search]");
    var searchResults = searchPage.querySelector("[data-search-results]");
    var searchEmpty = searchPage.querySelector("[data-search-empty]");
    var searchStatus = searchPage.querySelector("[data-search-status]");
    var searchCount = searchPage.querySelector("[data-search-count]");
    var searchIndex = null;
    function currentDict() {
      var lang = document.documentElement.lang || "en";
      return I18N[lang] || I18N.en;
    }
    function runSiteSearch() {
      if (!searchIndex) return;
      renderSearchResults(
        searchIndex,
        searchInput ? searchInput.value : "",
        searchResults,
        searchEmpty,
        searchCount,
        currentDict()
      );
    }
    fetch("/assets/search-index-2027.json")
      .then(function (response) { return response.json(); })
      .then(function (data) {
        searchIndex = Array.isArray(data) ? data : [];
        if (searchStatus) searchStatus.hidden = true;
        runSiteSearch();
      })
      .catch(function () {
        searchIndex = [];
        if (searchStatus) searchStatus.hidden = true;
        runSiteSearch();
      });
    if (searchInput) {
      searchInput.addEventListener("input", runSiteSearch);
    }
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        window.setTimeout(runSiteSearch, 0);
      });
    });
  }

  document.querySelectorAll("[data-feeds-drawer]").forEach(function (drawer) {
    if (window.matchMedia("(min-width: 48rem)").matches) {
      drawer.setAttribute("open", "");
    }
  });

  var lightbox = document.querySelector("[data-sheet-lightbox]");
  var lightboxImage = lightbox && lightbox.querySelector("[data-sheet-lightbox-image]");
  var lightboxScroller = lightbox && lightbox.querySelector("[data-sheet-lightbox-scroller]");
  var lightboxTrigger = null;
  var lightboxZoom = 1;

  function setLightboxZoom(level) {
    lightboxZoom = level;
    if (lightboxImage) {
      lightboxImage.style.width = (level * 100) + "%";
    }
    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {
      var value = Number(btn.getAttribute("data-zoom-level"));
      btn.classList.toggle("is-active", value === level);
    });
  }

  function lightboxFocusables() {
    if (!lightbox) return [];
    return Array.prototype.slice.call(
      lightbox.querySelectorAll(
        "button:not([disabled]), [href], input, select, textarea, [tabindex]:not([tabindex='-1'])"
      )
    ).filter(function (el) {
      return !el.hasAttribute("hidden") && el.offsetParent !== null;
    });
  }

  function openLightbox() {
    if (!lightbox || !page) return;
    var source = page.querySelector("[data-sheet-image]");
    if (!source || !lightboxImage) return;
    lightboxTrigger = document.activeElement;
    lightboxImage.setAttribute("src", source.getAttribute("src") || "");
    lightboxImage.setAttribute("alt", source.getAttribute("alt") || "");
    lightbox.classList.add("is-open");
    lightbox.removeAttribute("hidden");
    document.body.style.overflow = "hidden";
    setLightboxZoom(1);
    if (lightboxScroller) {
      lightboxScroller.scrollLeft = 0;
      lightboxScroller.scrollTop = 0;
    }
    var closeBtn = lightbox.querySelector("[data-sheet-lightbox-close]");
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    if (!lightbox || !lightbox.classList.contains("is-open")) return;
    lightbox.classList.remove("is-open");
    lightbox.setAttribute("hidden", "");
    document.body.style.overflow = "";
    if (lightboxTrigger && typeof lightboxTrigger.focus === "function") {
      lightboxTrigger.focus();
    }
    lightboxTrigger = null;
  }

  if (lightbox) {
    document.querySelectorAll("[data-sheet-zoom], [data-sheet-zoom-open]").forEach(function (el) {
      el.addEventListener("click", function (event) {
        event.preventDefault();
        openLightbox();
      });
      el.addEventListener("keydown", function (event) {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          openLightbox();
        }
      });
    });
    var closeControl = lightbox.querySelector("[data-sheet-lightbox-close]");
    if (closeControl) {
      closeControl.addEventListener("click", closeLightbox);
    }
    var backdrop = lightbox.querySelector("[data-sheet-lightbox-backdrop]");
    if (backdrop) {
      backdrop.addEventListener("click", closeLightbox);
    }
    document.querySelectorAll("[data-zoom-level]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        setLightboxZoom(Number(btn.getAttribute("data-zoom-level")) || 1);
      });
    });
    lightbox.addEventListener("keydown", function (event) {
      if (event.key !== "Tab" || !lightbox.classList.contains("is-open")) return;
      var nodes = lightboxFocusables();
      if (!nodes.length) return;
      var first = nodes[0];
      var last = nodes[nodes.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    });
  }

  function navTo(selector) {
    var link = document.querySelector(selector);
    if (link && link.getAttribute("href")) {
      window.location.href = link.getAttribute("href");
    }
  }

  function focusInField() {
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
  }

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      closeLightbox();
      return;
    }
    if (focusInField() || !page || (lightbox && lightbox.classList.contains("is-open"))) return;
    var view = page.getAttribute("data-view");
    if (event.key === "ArrowLeft") {
      if (view === "monthly") navTo("[data-month-prev]");
      else navTo("[data-nav-prev]");
    }
    if (event.key === "ArrowRight") {
      if (view === "monthly") navTo("[data-month-next]");
      else navTo("[data-nav-next]");
    }
  });

  var touchStartX = null;
  var touchStartY = null;
  document.addEventListener(
    "touchstart",
    function (event) {
      if (focusInField() || !event.changedTouches || !event.changedTouches.length) {
        touchStartX = null;
        touchStartY = null;
        return;
      }
      touchStartX = event.changedTouches[0].clientX;
      touchStartY = event.changedTouches[0].clientY;
    },
    { passive: true }
  );
  document.addEventListener(
    "touchend",
    function (event) {
      if (touchStartX === null || touchStartY === null || focusInField() || !page) return;
      if (!event.changedTouches || !event.changedTouches.length) return;
      var dx = event.changedTouches[0].clientX - touchStartX;
      var dy = event.changedTouches[0].clientY - touchStartY;
      touchStartX = null;
      touchStartY = null;
      if (Math.abs(dx) < 56 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      var view = page.getAttribute("data-view");
      if (dx > 0) {
        if (view === "monthly") navTo("[data-month-prev]");
        else navTo("[data-nav-prev]");
      } else {
        if (view === "monthly") navTo("[data-month-next]");
        else navTo("[data-nav-next]");
      }
    },
    { passive: true }
  );

  window.addEventListener("hashchange", applyLocation);
  applyLocation();

  var deferredInstall = null;
  var installBtn = document.querySelector("[data-install-app]");
  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    deferredInstall = event;
    if (installBtn) {
      installBtn.classList.add("is-visible");
    }
  });
  if (installBtn) {
    installBtn.addEventListener("click", function () {
      if (!deferredInstall) return;
      var promptEvent = deferredInstall;
      deferredInstall = null;
      installBtn.classList.remove("is-visible");
      promptEvent.prompt();
    });
  }
  window.addEventListener("appinstalled", function () {
    deferredInstall = null;
    if (installBtn) {
      installBtn.classList.remove("is-visible");
    }
  });

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () {});
    });
  }
})();
