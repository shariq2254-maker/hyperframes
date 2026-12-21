"""The 20 parts of the Sūrah Al-Kahf class series.

Each part names its opening and closing phrases (the clip is cut there), a
hook title, and beats: lists of (trigger phrase, card). A card appears on the
first word of its phrase. Verses are cards with Arabic text typed from the
mushaf (not from the transcript): "mute" hides captions while the speaker
recites in Arabic; otherwise captions keep running under the card.

Qur'an and hadith Arabic here was typed by hand: have it checked before posting.
"""

from series import A, BIG, G, N, S, Wc

PARTS = [
    dict(
        title="Two Types of Muslims", from_="There are two types of Muslims", to="who listen and obey.", near=400,
        emph=["obey", "listen", "arrogant", "sinful", "negotiate", "successful", "Muslims"],
        beats=[
            [("two types", BIG("2", "TYPES OF MUSLIMS", "left")), ("I listen", G("“I listen & I obey”", None, "right", 50))],
            [("full of shortcomings", Wc("Full of shortcomings", "BUT HUMBLE", "top")), ("100 times better", S("100× BETTER", "stamp", 90))],
            [("arrogant", N("Less sins…", "BUT ARROGANT", "left")), ("negotiate", G("Wants to negotiate", "“IS IT HARAM? WHICH SCHOLAR?”", "right", 46))],
            [("philosophical", Wc("Looking for an exit", "FROM SIMPLY OBEYING", "top", 52)),
             ("most successful", G("The most successful", "THOSE WHO LISTEN & OBEY", "low", 58))],
        ],
        verses=[],
    ),
    dict(
        title="Late Again? It's Not Your Culture", from_="One wrong turn, one wrong turn,", to="you came late to every event.", near=560,
        emph=["early", "late", "lazy", "irresponsible", "culture", "Quran", "Allah"],
        beats=[
            [("One wrong turn", Wc("One wrong turn", "+8 MINUTES ON THE ETA", "top", 54)),
             ("leave early", G("Leave early → arrive early", None, "mid", 52))],
            [("Arab culture", N("“It's our culture”", "ARAB · DESI · FILIPINO", "left", 46)),
             ("half an hour late", Wc("30 MIN LATE", "EVERY TIME", "right", 54))],
            [("lazy person", S("LAZY", "stamp", 110)), ("irresponsible", G("Irresponsible", "NOT CULTURE", "low", 58))],
            [("appointment", BIG("8:00", "THE APPOINTMENT", "left")), ("you leave at", G("Leave at 7:00", "ARRIVE 7:30 – 7:45", "right", 52)),
             ("recite some Quran", Wc("Sit in the car", "RECITE QUR’ĀN · REMEMBER ALLAH", "low", 50))],
        ],
        verses=[],
    ),
    dict(
        title="Why Ask the Dead When Allah Hears You?", title_size=56, from_="It's funny that a Muslim", to="mind -boggling realities of the world.", near=720,
        emph=["dead", "helpless", "grave", "Allah", "bones", "Wali", "respond", "prostration"],
        beats=[
            [("looks down upon", Wc("He mocks idol-worship…", None, "top", 54)),
             ("dead in the grave", S("A DEAD MAN?", "stamp", 86))],
            [("Barzakh", A("الْبَرْزَخ", "AL-BARZAKH · NO ACCESS", "top")),
             ("decayed bones", N("Decayed bones", "WHAT'S IN THE GRAVE", "left", 46)),
             ("Wali of Allah", G("“He's a Walī”", "WE DON'T KNOW", "right", 48))],
            [("deliver a message", Wc("“Deliver my message”", "“INTERCEDE FOR ME”", "top", 50))],
        ],
        verses=[
            dict(from_="Call on me,", to=3.2, ar="ادْعُونِي أَسْتَجِبْ لَكُمْ", en="“Call upon Me; I will respond to you.”", ref="Sūrah Ghāfir · 40:60"),
            dict(from_="All places of prostration", to=5.5, ar="وَأَنَّ الْمَسَاجِدَ لِلَّهِ فَلَا تَدْعُوا مَعَ اللَّهِ أَحَدًا",
                 en="“The places of prostration are for Allah, so do not call upon anyone along with Allah.”", ref="Sūrah Al-Jinn · 72:18"),
        ],
    ),
    dict(
        title="Sūrah Al-Kahf in One Word: TESTS", title_size=58, from_="And the scholars say", to="the fitnah of women is greater than the fitnah of the dajjal.", near=840,
        emph=["test", "tested", "tests", "fitnah", "dajjal", "protection", "women", "patients", "trials", "tribulations"],
        beats=[
            [("main theme", A("ابْتِلَاء", "IBTILĀ’ · THE TEST", "top", 84))],
            [("people of the cave", N("People of the Cave", "TESTED", "left", 46)), ("gardens", N("Man of the 2 gardens", "TESTED", "right", 44)),
             ("patients", N("Mūsā & Al-Khaḍir", "TESTED WITH PATIENCE", "lowleft", 44)), ("yājūj,", N("Dhul-Qarnayn", "YA’JŪJ & MA’JŪJ", "lowright", 44))],
            [("tests, tribulations", G("TESTS · TRIALS · TRIBULATIONS", None, "top", 50))],
            [("greatest fitnah", S("GREATEST FITNAH", "stamp", 76)), ("only one fitnah", Wc("Only ONE is greater…", None, "top", 54)),
             ("Women.", G("Women", "FOR THE BROTHERS", "low", 70))],
        ],
        verses=[
            dict(from_="whoever memorizes", to=7.5, kind="hadith", head="The Prophet ﷺ said",
                 ar="مَنْ حَفِظَ عَشْرَ آيَاتٍ مِنْ أَوَّلِ سُورَةِ الْكَهْفِ عُصِمَ مِنَ الدَّجَّالِ",
                 en="“Whoever memorises ten āyāt from the beginning of Sūrat al-Kahf will be protected from the Dajjāl.”", ref="Ṣaḥīḥ Muslim · 809"),
        ],
    ),
    dict(
        title="Keep the Dunyā in Your Hand, Not Your Heart", title_size=52, from_="It is okay for you to be rich.", to="It's a fitnah we cannot afford.", near=930,
        emph=["rich", "wealthy", "heart", "hand", "dunya", "millionaire", "zuhd", "priority", "warning"],
        beats=[
            [("okay for you to be rich", G("It's OK to be rich", None, "top", 60)), ("decent car", Wc("A decent home · a decent car", None, "mid", 46))],
            [("most important priority", S("NOT YOUR PRIORITY", "stamp", 70)), ("occupies your heart", N("No time for Allah?", None, "low", 50))],
            [("Abdurrahman", G("‘Abd ar-Raḥmān ibn ‘Awf", "MILLIONAIRE", "top", 46)), ("Uthman", N("‘Uthmān ibn ‘Affān", "EQUIPPED AN ARMY", "left", 40)),
             ("Abu Bakr", N("Abū Bakr aṣ-Ṣiddīq", "WELL OFF", "right", 40)), ("in the hands", Wc("Dunyā in their HANDS", None, "low", 54))],
            [("into your heart", G("Never let it into your HEART", None, "top", 54)), ("They forgot", S("FORGOT ALLAH", "stamp", 80))],
        ],
        verses=[],
    ),
    dict(
        title="Abu Lahab Couldn't Even Pretend", from_="He went on the mountain of Safa.", to="the signs of the Prophet, alaihi salatu salam.", near=1140,
        emph=["Safa", "lie", "lying", "punishment", "perish", "pretend", "Jahannam", "miracles", "control"],
        beats=[
            [("mountain of Safa", G("Mount Ṣafā", "THE PROPHET ﷺ CALLS HIS PEOPLE", "top", 64)), ("an army", Wc("“An army behind this mountain?”", None, "mid", 46))],
            [("never caught you lying", S("NEVER LIED", "stamp", 96)), ("severe punishment", N("A severe punishment", "THE WARNING", "low", 50))],
            [("Abu Lahab say", A("أَبُو لَهَب", "ABŪ LAHAB", "top")), ("belittling", Wc("Belittling the Prophet ﷺ", None, "mid", 48))],
            [("pretend", G("All he had to do: PRETEND", None, "top", 54)), ("already declared", S("JAHANNAM", "stamp", 100)),
             ("miracles of the Quran", Wc("A miracle of the Qur’ān", "ALLAH IS IN CONTROL", "low", 50))],
        ],
        verses=[
            dict(from_="Allah revealed the surah", to=8.0, ar="تَبَّتْ يَدَا أَبِي لَهَبٍ وَتَبَّ",
                 en="“May the hands of Abū Lahab perish, and he has perished.”", ref="Sūrah Al-Masad · 111:1"),
        ],
    ),
    dict(
        title="The Real Pandemic of the Ummah", from_="I think one of the biggest pandemics,", to="your life and your children's life.", near=1370,
        emph=["pandemic", "knowledge", "culture", "innovated", "forefathers", "seriously", "obligation", "integrated"],
        beats=[
            [("biggest pandemics", G("The REAL pandemic", None, "top", 66))],
            [("divorce", Wc("Muslims", None, "left", 58)), ("knowledge.", Wc("Knowledge", None, "right", 58)), ("replaced", S("DIVORCED", "stamp", 90))],
            [("Culture.", G("Knowledge → replaced by CULTURE", None, "top", 50)), ("innovated", N("Innovation", None, "left", 50)),
             ("blind following", N("Blind following", None, "right", 50))],
            [("my forefathers", Wc("“My forefathers did it”", None, "top", 52)), ("not part of Islam", S("NOT ISLAM", "stamp", 96))],
            [("huge obligation", G("Seek knowledge seriously", None, "top", 54)), ("side hobby", N("Not a side hobby", None, "left", 46)),
             ("integrated", Wc("Part of your life", "& YOUR CHILDREN'S", "right", 46))],
        ],
        verses=[],
    ),
    dict(
        title="Every One of You Is a Shepherd", from_="each one of you is a shepherd", to="between them and Allah.", near=1530,
        emph=["shepherd", "asked", "responsibility", "boss", "guidance", "guides", "check"],
        beats=[
            [("the man, the man", G("In your house, YOU are responsible", None, "top", 48))],
            [("your wife", N("Your wife", None, "left", 54)), ("your daughter", N("Your daughter", None, "right", 54)),
             ("your children", Wc("Your children", None, "low", 56))],
            [("your responsibility", S("YOUR RESPONSIBILITY", "stamp", 70))],
            [("control their hearts", Wc("Control their hearts?", "NO", "top", 56))],
            [("keeping them in check", G("Keep them in check", "THAT IS ON YOU", "top", 58)),
             ("between them and Allah", N("The rest", "IS BETWEEN THEM & ALLAH", "low", 50))],
        ],
        verses=[
            dict(from_="each one of you is a shepherd", to=4.0, kind="hadith", head="The Prophet ﷺ said",
                 ar="كُلُّكُمْ رَاعٍ وَكُلُّكُمْ مَسْئُولٌ عَنْ رَعِيَّتِهِ",
                 en="“Each of you is a shepherd, and each of you will be asked about his flock.”", ref="Al-Bukhārī & Muslim"),
            dict(from_="You do not guide", to=7.0, ar="إِنَّكَ لَا تَهْدِي مَنْ أَحْبَبْتَ وَلَٰكِنَّ اللَّهَ يَهْدِي مَن يَشَاءُ",
                 en="“Indeed, you do not guide whom you love, but Allah guides whom He wills.”", ref="Sūrah Al-Qaṣaṣ · 28:56"),
        ],
    ),
    dict(
        title="Mr. I-Know-Everything Can't Memorise a Duʿā’?", title_size=50, from_="How many of you get on the airline", to="the only thing that we can offer our kids.", near=1776,
        emph=["Safar", "memorize", "shaitan", "discipline", "determination", "seriously", "kids", "zikr"],
        beats=[
            [("get on the airline", G("The duʿā’ of travel", "DO YOU KNOW IT BY HEART?", "top", 58)), ("loudspeakers", Wc("Still waiting for the pilot?", None, "mid", 48))],
            [("I know everything", S("MR. I KNOW EVERYTHING", "stamp", 62)), ("two languages", N("2–3 languages", None, "lowleft", 50)),
             ("engineer", N("Engineer · Doctor", None, "right", 48))],
            [("simple zikr", Wc("…but one simple dhikr?", None, "top", 56)), ("from the shaitan", G("That's from Shayṭān", None, "low", 60))],
            [("a line and a half", BIG("1½", "LINES · THAT'S ALL", "left")), ("discipline", G("Discipline", None, "right", 58)),
             ("determination", Wc("Determination", None, "lowright", 50))],
        ],
        verses=[
            dict(from_="Allahumma anta", to=4.5, kind="hadith", head="Duʿā’ of travel", mute=True,
                 ar="اللَّهُمَّ أَنْتَ الصَّاحِبُ فِي السَّفَرِ وَالْخَلِيفَةُ فِي الْأَهْلِ",
                 en="“O Allah, You are the Companion on the journey and the One who looks after the family.”", ref="Ṣaḥīḥ Muslim · 1342"),
        ],
    ),
    dict(
        title="Save Yourself Before You Save Your Family", title_size=52, from_="Let's implement it, ya kwan.", to="So you begin with yourself.", near=1860,
        emph=["barrier", "yourself", "family", "safe", "save", "drowning", "taqwa"],
        beats=[
            [("Let's implement", G("Let's IMPLEMENT it", None, "top", 62))],
            [("vocabulary", A("قُوا", "QŪ · PROTECT", "left", 80)), ("taqwa", A("تَقْوَى", "TAQWĀ", "right", 80, gold=False)),
             ("barrier", Wc("Place a BARRIER", None, "low", 58))],
            [("Who first?", BIG("1st", "YOURSELF", "left")), ("drowning", N("Two drowning friends?", None, "right", 44))],
            [("You have to be safe", G("Be safe → then save others", None, "top", 54)), ("save your family", Wc("Save yourself", "THEN YOUR FAMILY", "low", 54))],
        ],
        verses=[
            dict(from_="All you who have believed,", to=4.5, ar="يَا أَيُّهَا الَّذِينَ آمَنُوا قُوا أَنفُسَكُمْ وَأَهْلِيكُمْ نَارًا",
                 en="“O you who have believed, protect yourselves and your families from a Fire.”", ref="Sūrah At-Taḥrīm · 66:6"),
        ],
    ),
    dict(
        title="Maryam Shook the Palm Tree", from_="She had just given birth, brothers.", to="That is true tawakkur.", near=2230,
        emph=["Maryam", "effort", "palm", "tawakkur", "means", "trust", "job"],
        beats=[
            [("given birth", A("مَرْيَم", "MARYAM عليها السلام", "top", 84)), ("overwhelmed", Wc("Exhausted · overwhelmed", None, "mid", 50))],
            [("shook it for two weeks", N("Shake a palm tree?", "IT WON'T MOVE", "left", 44)), ("Macho Man", Wc("Even the Hulk…", None, "right", 46))],
            [("make an effort", S("MAKE AN EFFORT", "stamp", 76))],
            [("loses his job", N("Quits his job…", None, "left", 50)), ("I have tawakkur", G("“I have tawakkul”", None, "right", 50)),
             ("before you quit", Wc("Where was it BEFORE?", None, "low", 54))],
            [("utilizing the means", A("تَوَكُّل", "TAWAKKUL = MEANS + HEART ON ALLAH", "top", 80)),
             ("true tawakkur", S("TRUE TAWAKKUL", "stamp", 80))],
        ],
        verses=[
            dict(from_="shake the trunk", to=5.0, ar="وَهُزِّي إِلَيْكِ بِجِذْعِ النَّخْلَةِ تُسَاقِطْ عَلَيْكِ رُطَبًا جَنِيًّا",
                 en="“And shake toward you the trunk of the palm tree; it will drop upon you ripe, fresh dates.”", ref="Sūrah Maryam · 19:25"),
        ],
    ),
    dict(
        title="Stop Raising Snowflakes", from_="Because there are two ways of raising children,", to="nothing will allow their fortress to collapse like shirk.", near=2510,
        emph=["snowflakes", "fragile", "fortress", "Tawheed", "shirk", "fitan"],
        beats=[
            [("two ways", BIG("2", "WAYS OF RAISING CHILDREN", "left")), ("old school", N("Old school", "BELTS · SLIPPERS", "right", 48))],
            [("modern way", Wc("The modern way", "“NO CANDY TODAY”", "top", 54))],
            [("snowflakes", S("SNOWFLAKES", "stamp", 92)), ("Too fragile", Wc("Too fragile", "CAN'T FACE LIFE", "low", 56))],
            [("every corner", G("Fitan from every corner", None, "top", 54)), ("fortress", N("Your child", "MUST BE A FORTRESS", "left", 50))],
            [("greater fortress", A("التَّوْحِيد", "TAWḤĪD · THE FORTRESS", "top", 80)), ("collapse like shirk", S("SHIRK", "stamp", 110))],
        ],
        verses=[],
    ),
    dict(
        title="The One Sin Allah Will Not Forgive", title_size=56, from_="Yes, all day I'm going to speak about Tawheed", to="the only ticket to Jannah.", near=2575,
        emph=["Tawheed", "shirk", "Jannah", "unforgivable", "salvation", "hellfire", "eternity", "ticket"],
        beats=[
            [("all day", G("All day: TAWḤĪD", None, "top", 62)), ("why Allah created us", Wc("Why Allah created us", None, "mid", 52))],
            [("never ever smell", S("NEVER SMELL JANNAH", "stamp", 64)), ("is shirk", A("الشِّرْك", "SHIRK", "low", 80))],
            [("praying your whole life", N("A whole life of prayer…", None, "top", 48)), ("save me from", Wc("“Jesus, save me”", "ONE WORD BEFORE DEATH", "low", 50))],
            [("unforgivable", S("UNFORGIVABLE", "stamp", 88))],
            [("know everything about Tawheed", G("Learn Tawḥīd → acquire it", None, "top", 50)), ("avoid it", N("Learn shirk → avoid it", None, "mid", 48)),
             ("only ticket", Wc("The ONLY ticket to Jannah", None, "low", 52))],
        ],
        verses=[
            dict(from_="Allah does not forgive the partners", to=5.0, ar="إِنَّ اللَّهَ لَا يَغْفِرُ أَن يُشْرَكَ بِهِ",
                 en="“Indeed, Allah does not forgive that partners be associated with Him.”", ref="Sūrah An-Nisā’ · 4:48"),
        ],
    ),
    dict(
        title="Alone in the Grave", from_="We will all die.", to="you will be asked about your children.", near=2655,
        emph=["die", "grave", "inheritance", "righteous", "dua", "preparing", "asked"],
        beats=[
            [("We will all die", S("WE WILL ALL DIE", "stamp", 80)), ("hundred years", N("Even at 100 years", None, "low", 50))],
            [("by yourself", G("Into the grave — ALONE", None, "top", 58)), ("a few days", Wc("They remember you…", "FOR A FEW DAYS", "mid", 50))],
            [("division of inheritance", N("Then: the inheritance", "“WHAT DO I GET?”", "top", 50))],
            [("righteous children", G("A righteous child", "WHO MAKES DUʿĀ’ FOR YOU", "top", 58))],
            [("you're gone", S("YOU'RE GONE", "stamp", 88)), ("what are you preparing", Wc("What are you preparing?", None, "low", 54))],
        ],
        verses=[
            dict(from_="Waladun Salihun", to=5.0, kind="hadith", head="The Prophet ﷺ said", mute=True,
                 ar="أَوْ وَلَدٍ صَالِحٍ يَدْعُو لَهُ",
                 en="“…or a righteous child who supplicates for him.”", ref="Ṣaḥīḥ Muslim · 1631"),
        ],
    ),
    dict(
        title="Be Careful Who You Learn Islam From", title_size=54, from_="Today the da 'wah scene,", to="not everybody is qualified to speak about the deen of Allah.", near=3065,
        emph=["YouTube", "clowns", "selective", "surgeon", "qualified", "innovation", "ignorance"],
        beats=[
            [("YouTube", G("“I'll learn Islam on YouTube”", None, "top", 52)), ("never work", S("WON'T WORK", "stamp", 90))],
            [("plenty of clowns", N("Clowns", "ACTING IN THE NAME OF ISLAM", "left", 54)), ("merchandise", Wc("Islam as a product", None, "right", 46))],
            [("calling to themselves", G("Calling to THEMSELVES", None, "top", 56)), ("innovation", N("…or to innovation", None, "low", 50))],
            [("extremely selective", S("BE SELECTIVE", "stamp", 86)), ("operate on your child", Wc("Any doctor for your child?", "NO — A QUALIFIED SURGEON", "low", 46))],
            [("Many mouths", G("Many mouths are open", None, "top", 54)), ("not everybody is qualified", N("Not everyone is qualified", "TO SPEAK ABOUT THE DĪN", "low", 46))],
        ],
        verses=[],
    ),
    dict(
        title="The Easiest Worship on Your Tongue", from_="And what are the baqiyaat al -salihaat?", to="establishing tawheed again and again on your tongue.", near=3150,
        emph=["dhikr", "remembrance", "easiest", "tongue", "tawheed", "subhanallah", "alhamdulillah"],
        beats=[
            [("baqiyaat al -salihaat?", A("الْبَاقِيَاتُ الصَّالِحَات", "THE LASTING GOOD DEEDS", "top", 70))],
            [("two opinions", BIG("2", "OPINIONS", "left")), ("generic", N("Generic", "ANY GOOD DEED", "right", 50))],
            [("driving your car", N("Driving · on the metro", None, "left", 44)), ("easiest act of worship", G("The easiest worship", "ON YOUR TONGUE", "right", 48))],
            [("run a marathon", Wc("No marathon needed", None, "top", 54)), ("establishing tawheed", S("TAWḤĪD", "stamp", 110))],
        ],
        verses=[
            dict(from_="And specific.", to=9.0, kind="hadith", head="Al-Bāqiyāt aṣ-Ṣāliḥāt",
                 ar="سُبْحَانَ اللَّهِ وَالْحَمْدُ لِلَّهِ وَلَا إِلَٰهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ",
                 en="“Glory be to Allah, all praise is for Allah, none has the right to be worshipped but Allah, Allah is the Greatest, and there is no might nor power except with Allah.”", ref="Aḥmad · An-Nasā’ī (Al-Kubrā)"),
        ],
    ),
    dict(
        title="Reading the Qur'ān Without Understanding", title_size=52, from_="Imagine someone taught me how to speak Italian", to="your mother language.", near=3355,
        emph=["Italian", "medicine", "doctor", "purpose", "understand", "language", "reflect"],
        beats=[
            [("Italian", G("Reading Italian…", "WITHOUT KNOWING THE WORDS", "top", 60)), ("medical book", N("A medical book", "EVERY DAY", "left", 50))],
            [("Cappuccino", Wc("Cappuccino · Spaghetti", "“I HAVE NO IDEA WHAT I'M SAYING”", "top", 50))],
            [("the azhar", N("You get the reward", None, "left", 48)), ("purpose of the Quran", G("But the PURPOSE?", None, "right", 50))],
            [("never become a doctor", S("NEVER A DOCTOR", "stamp", 78))],
            [("you owe it to yourself", G("You owe it to yourself", None, "top", 56)), ("mother language", Wc("Read it in YOUR language", None, "low", 54))],
        ],
        verses=[],
    ),
    dict(
        title="The Biggest Losers in the World", from_="Do you want to know who are the biggest losers in the world?", to="he's actually rightly guided.", near=3500,
        emph=["losers", "astray", "scariest", "excellent", "deceive", "beautify", "guided"],
        beats=[
            [("gone astray", N("Their effort: LOST", None, "top", 54)), ("scariest part", G("The scariest part…", None, "low", 58))],
            [("believe that they're doing excellent", G("They think they're doing EXCELLENT", None, "top", 50))],
            [("deceive", A("الشَّيْطَان", "HOW SHAYṬĀN DECEIVES", "top", 76)), ("beautify", Wc("He BEAUTIFIES falsehood", None, "low", 52))],
            [("rightly guided", S("“I'M GUIDED”?", "stamp", 84))],
        ],
        verses=[
            dict(from_="Do you want to know who are the biggest losers in the world?", to=13.0, mute=False,
                 ar="قُلْ هَلْ نُنَبِّئُكُم بِالْأَخْسَرِينَ أَعْمَالًا ۝ الَّذِينَ ضَلَّ سَعْيُهُمْ فِي الْحَيَاةِ الدُّنْيَا وَهُمْ يَحْسَبُونَ أَنَّهُمْ يُحْسِنُونَ صُنْعًا",
                 en="“Say: shall We inform you of the greatest losers in deeds? Those whose effort is lost in worldly life, while they think they are doing well.”", ref="Sūrah Al-Kahf · 18:103–104"),
        ],
    ),
    dict(
        title="Never Reject the Truth", from_="This is how the hearts and the vision get turned over.", to="This is a very severe warning from Allah SWT.", near=3580,
        emph=["truth", "reject", "deviate", "hearts", "weak", "punish", "warning", "astray"],
        beats=[
            [("turned over", G("Hearts get TURNED", None, "top", 62))],
            [("sees the truth", N("Sees the truth…", "AND REJECTS IT", "top", 52)), ("punishes them", S("PUNISHED", "stamp", 100))],
            [("play games", Wc("Don't play games with the Dīn", None, "top", 50))],
            [("I'm too weak", G("“I'm weak — I'm working on it”", None, "top", 50)), ("No problem.", N("NO PROBLEM", None, "low", 60))],
            [("No, this is not acceptable", S("“NOT ACCEPTABLE”", "stamp", 72)), ("severe warning", Wc("A severe warning", None, "low", 56))],
        ],
        verses=[
            dict(from_="And Allah warned us in the Quran.", to=6.0, ar="فَلَمَّا زَاغُوا أَزَاغَ اللَّهُ قُلُوبَهُمْ",
                 en="“So when they deviated, Allah caused their hearts to deviate.”", ref="Sūrah Aṣ-Ṣaff · 61:5"),
        ],
    ),
    dict(
        title="The Last Āyah of Sūrah Al-Kahf", from_="This is a message for those who worship the Prophet Muhammad,", to="anyone who worships with his Lord.", near=3690,
        emph=["man", "divine", "unseen", "revelation", "one", "righteous", "associate", "worship"],
        beats=[
            [("a message for those", G("A message", "FOR THOSE WHO WORSHIP THE PROPHET ﷺ", "top", 60))],
            [("He is not divine", N("Not divine", None, "left", 54)), ("doesn't know the unseen", N("Doesn't know the unseen", None, "right", 44))],
            [("revelation", G("The difference: REVELATION", None, "top", 52))],
        ],
        verses=[
            dict(from_="Wait. Say, I'm a man like you.", to=40.0,
                 ar="قُلْ إِنَّمَا أَنَا بَشَرٌ مِّثْلُكُمْ يُوحَىٰ إِلَيَّ أَنَّمَا إِلَٰهُكُمْ إِلَٰهٌ وَاحِدٌ ۖ فَمَن كَانَ يَرْجُو لِقَاءَ رَبِّهِ فَلْيَعْمَلْ عَمَلًا صَالِحًا وَلَا يُشْرِكْ بِعِبَادَةِ رَبِّهِ أَحَدًا",
                 en="“Say: I am only a man like you, to whom it has been revealed that your god is one God. So whoever hopes for the meeting with his Lord — let him do righteous work and not associate in the worship of his Lord anyone.”",
                 ref="Sūrah Al-Kahf · 18:110"),
        ],
    ),
]

# drop placeholders, number in lecture order
PARTS = sorted((p for p in PARTS if not p.get("skip")), key=lambda p: p["near"])
for i, p in enumerate(PARTS):
    p["n"] = i + 1
    p["from"] = p.pop("from_")
    for v in p["verses"]:
        v["from"] = v.pop("from_")
PARTS[-1]["last"] = True
