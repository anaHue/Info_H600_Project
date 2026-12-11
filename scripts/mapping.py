# DICT / MAPPING TABLE (MT)
MT_PITCH = {
    0: "C",
    1: "C#/Db",
    2: "D",
    3: "D#/Eb",
    4: "E",
    5: "F",
    6: "F#/Gb",
    7: "G",
    8: "G#/Ab",
    9: "A",
    10: "A#/Bb",
    11: "B",
}

MT_WORD_CLASS_OLD = {
    "genre": r"\b(rap|hip ?hop|trap|country|rock|punk|metal|edm|house|techno|electro|dubstep|dance|pop|jazz|indie|rnb|r b|reggae|latin|spanish|classical|alternative|folk|blues|soul|worship|christian|gospel|disney)\b",
    "activity": r"\b(workout|gym|running|run|lifting|cardio|study|studying|sleep|driving|drive|road ?trip|car|work|cleaning|shower)\b",
    "mood": r"\b(chill|chillin|relax|mellow|calm|sad|feels|feel good|happy|mood|vibes|hype|lit|turnt|turn up|pump up|love|heartbreak|angry|fire)\b",
    "moment": r"\b(christmas|xmas|holiday|holidays|summer|winter|spring|fall|halloween|party|wedding|pregame|night|morning|beach)\b",
    "era": r"\b(throwback|throwbacks|tbt|oldies|old|classic|classics|[0-9]0 ?s|2000 ?s|2015|2016|2017)\b",
}


MT_WORD_CLASS = {
    "genre": r"\b(country|new country|old country|texas country|classic country|country music|country jams|country favorites|country mix|good country|summer country|rap|hip ?hop|rap hip hop|chill rap|old school rap|old rap|hip hop rap|trap|r ?b|rnb|rock|classic rock|old rock|hard rock|soft rock|alternative rock|alt rock|punk|punk rock|pop punk|metal|edm|electronic|electronica|electro|electric|dubstep|house|deep house|techno|trance|dancehall|dance|dance music|disco|funk|funky|reggae|latin|latino|spanish|espanol|musica|reggaeton|banda|corridos|cumbias|bachata|salsa|jazz|jazzy|classical|indie|alternative|alt|folk|bluegrass|blues|soul|motown|gospel|christian|christian music|christian rap|worship|worship music|praise|hymns|jesus|jesus music|jesus jams|disney|k ?pop|hindi|french|rock n roll|rock en espanol|emo|acoustic|instrumental|instrumentals|piano|soundtracks|musicals|broadway|covers|freestyle|bass|dub|smooth|easy listening|easy|groove|groovy|groovin|jam|jamz|jammin|jams|beats|rnb|old school hip hop)\b",
    "mood": r"\b(chill|chillin|chillout|chill out|chill vibes|chill music|chill rap|chillax|relax|relaxing|mellow|calm|peace|quiet|soft|slow|sad|sad songs|the feels|all the feels|feels|feelings|in my feelings|blue|meh|deep|happy|happiness|feel good|feel good music|feelin good|good vibes|good times|good music|good songs|good stuff|the good stuff|the goods|good tunes|good|nice|vibes|vibez|vibe|vibin|vibing|mood|fire|hype|lit|litty|its lit|turnt|turn up|bump|bumpin|slaps|bangers|bangerz|dope|yeet|ratchet|pump|pumped|pump up|get pumped|motivation|inspiration|up|high|rage|heavy|sexy|sexy time|love|love songs|i love you|baby|nostalgia|memories|childhood|guilty pleasures|fun|awesome|cool|fresh|sunshine|happy|smooth|jazzy|quiet|sleepy|sleepy time|breathe|relaxing|rainy day|rainy days)\b",
    "era": r"\b(throwback|throwbacks|throw back|throwback jams|tbt|tb|oldies|oldies but goodies|old|old songs|old music|old jams|old skool|old school|old school hip hop|old school rap|old rap|classics|classic|the classics|classic rock|classic country|nostalgia|gold|2000s|2000 ?s|90s|90 ?s|80s|80 ?s|70s|70 ?s|2013|2014|2015|2016|2017|summer 2013|summer 2014|summer 2015|summer 2016|summer 2017|summer 15|summer 16|summer 17|summer17|summer 2k17|fall 2014|fall 2015|fall 2016|fall 2017|fall 16|fall 17|spring 2015|spring 2016|spring 2017|spring 17|winter 2016|january 2017|march 2017|april 2017|may 2017|june 2017|july 2017|august 2017|september 2017|october 2017|2015 top tracks)\b",
    "moment": r"\b(christmas|christmas music|christmas songs|xmas|halloween|summer|summertime|summer vibes|summer jams|summer playlist|summer country|summer 2013|summer 2014|summer 2015|summer 2016|summer 2017|summer 15|summer 16|summer 17|summer17|summer 2k17|winter|spring|autumn|fall|october|september|august|july|june|may|april|march|february|january|november|december|4th of july|nye|friday|party|party playlist|party mix|party music|party time|dance party|house party|pool party|pregame|pre game|grad party|birthday|prom|wedding|wedding playlist|wedding songs|wedding reception|wedding dinner|reception|cocktail hour|dinner|bbq|camp|lake|beach|pool|boat|vegas|california|mexico|america|church|sunday|sunday morning|morning|good morning|wake up|night|getting ready|cruise|cruisin|game day|gameday|football|basketball|spring break|travel|trip|road trip|roadtrip|road trippin|roadtrippin|on the road|car ride|car rides|car jams|car playlist|car music|windows down|driving|drive|plane|snowboarding|summer vibes)\b",
    "activity": r"\b(workout|workout playlist|workout music|workout mix|my high intensity workout|work out|gym|running|run|boostyourrun|cardio|lifting|lift|pump|warm up|zumba|volleyball|basketball|football|game day|gameday|sports|yoga|meditation|sleep|sleepy|sleepy time|study|studying|study music|focus|homework|writing|work|werk|cleaning|shower|driving|drive|road trip|roadtrip|road trippin|roadtrippin|car|car ride|car rides|car playlist|car music|on the road|cruisin|travel|trip|plane|gaming|wake up|getting ready|sing|sing along|dancing|dance|listen|relax|chill|breathe)\b",
}

MT_GENRE = {
    "hip-hop / rap": r"\b(rap|hip ?hop|hiphop|trap)\b",
    "country": r"\b(country)\b",
    "rock / metal": r"\b(rock|punk|metal|grunge)\b",
    "pop": r"\b(pop|top 40|top hits)\b",
    "electronic": r"\b(edm|house|techno|electro|electronic|dubstep|trance|chillstep)\b",
    "christian": r"\b(worship|christian|gospel|jesus|church|praise)\b",
    "r&b / soul": r"\b(rnb|r b|soul|motown|funk)\b",
    "latin": r"\b(latin|latino|spanish|reggaeton|salsa|bachata|cumbia)\b",
    "indie / alt": r"\b(indie|alternative|alt)\b",
    "disney / musicals": r"\b(disney|musicals?|broadway|soundtrack)\b",
    "jazz / blues": r"\b(jazz|blues)\b",
    "classical": r"\b(classical|piano|instrumental)\b",
    "folk / acoustic": r"\b(folk|acoustic)\b",
    "reggae": r"\b(reggae)\b",
}

MT_DECADE = {
    "60s": r"\b(60 ?s|sixties)\b",
    "70s": r"\b(70 ?s|seventies)\b",
    "80s": r"\b(80 ?s|eighties)\b",
    "90s": r"\b(90 ?s|nineties)\b",
    "2000s": r"\b(2000 ?s|00 ?s)\b",
}

MT_SOUND_CAT = {
    "workout": r"\b(workout|gym|running|run|lifting|cardio|pump up)\b",
    "party": r"\b(party|lit|litty|turnt|turn up|pregame|hype)\b",
    "chill": r"\b(chill|chillin|relax|mellow|calm)\b",
    "sleep": r"\b(sleep|sleeping|bedtime)\b",
    "study": r"\b(study|studying|focus)\b",
    "sad": r"\b(sad|feels|cry|heartbreak|broken)\b",
    "christmas": r"\b(christmas|xmas)\b",
    "rap": r"\b(rap|hip ?hop|trap)\b",
    "country": r"\b(country)\b",
    "rock": r"\b(rock|punk|metal)\b",
}
