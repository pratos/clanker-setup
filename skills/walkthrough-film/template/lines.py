# The narration: (id, scene, tone, text). Tones: normal, happy, excited, serious, thinking.
# Scenes are in order, and a scene's lines stay together. This sample is a stand-in; replace all of it.
VOICE = "caramel-2-female"
SPOKEN = {"Oh-sahn-way": "Ósanwë"}              # how the voice needs it spelled -> how it is written
HEARD = [(r"\boh[- ]sahn[- ]way\b|\bos[ao]n?w[aeiy]\w*", "osanwe"), ("favorite", "favourite"), ("judgment", "judgement")]
LINES = [
("h1","hook","thinking","Somewhere in your inbox, there's a delivery nobody is chasing."),
("a1","ask","normal","Let's start small. You ask one question, in plain English."),
("a2","ask","happy","It comes back with an answer, and the sources it read."),
("s1","start","normal","So pick one job that slips every week. Start there."),
]
