"""Emoji (with search keywords) and symbols shown in the Emoji / Symbols tabs.

Each emoji line is: <emoji> <space-separated search words>
"""

_EMOJI = {
    ("Smileys", "😀"): """
😀 grinning face happy smile
😃 grinning big eyes happy smile
😄 grinning smiling eyes happy laugh
😁 beaming grin teeth
😆 laughing squinting haha
😅 sweat smile relief nervous
🤣 rofl rolling floor laughing
😂 joy tears laughing lol
🙂 slightly smiling
🙃 upside down silly
😉 wink
😊 blush smiling eyes happy
😇 halo angel innocent
🥰 smiling hearts love adore
😍 heart eyes love
🤩 star struck excited
😘 kiss blowing love
😗 kissing
😚 kissing closed eyes
😋 yum delicious tongue
😛 tongue out
😜 winking tongue crazy
🤪 zany crazy goofy
😝 squinting tongue
🤑 money mouth rich
🤗 hug hugging
🤭 hand over mouth giggle oops
🤫 shush quiet secret
🤔 thinking hmm
🤐 zipper mouth quiet
🤨 raised eyebrow suspicious
😐 neutral meh
😑 expressionless
😶 no mouth speechless
😏 smirk
😒 unamused annoyed
🙄 eye roll
😬 grimace awkward
😮‍💨 exhale sigh relief
🤥 lying liar
😌 relieved calm
😔 pensive sad
😪 sleepy
🤤 drooling
😴 sleeping zzz
😷 mask sick
🤒 thermometer sick fever
🤕 bandage hurt
🤢 nauseated sick
🤮 vomiting sick
🥵 hot sweating
🥶 cold freezing
🥴 woozy dizzy drunk
😵 dizzy
🤯 mind blown exploding head
🤠 cowboy
🥳 party celebrate birthday
😎 sunglasses cool
🤓 nerd glasses
🧐 monocle curious
😕 confused
😟 worried
🙁 slightly frowning
☹️ frowning sad
😮 open mouth surprised
😯 hushed
😲 astonished shocked
😳 flushed embarrassed
🥺 pleading puppy eyes please
🥹 holding back tears grateful
😦 frowning open mouth
😧 anguished
😨 fearful scared
😰 anxious sweat
😥 sad relieved
😢 crying tear sad
😭 sobbing crying loudly
😱 screaming fear
😖 confounded
😣 persevering
😞 disappointed
😓 downcast sweat
😩 weary tired
😫 tired
🥱 yawning bored
😤 triumph huff
😡 pouting angry rage
😠 angry mad
🤬 cursing swearing
😈 smiling devil horns
👿 angry devil
💀 skull dead
☠️ skull crossbones
💩 poop
🤡 clown
👻 ghost
👽 alien
🤖 robot
😺 cat smiling
😹 cat joy tears
😻 cat heart eyes
🙈 see no evil monkey
🙉 hear no evil monkey
🙊 speak no evil monkey
""",
    ("People", "🧑"): """
👶 baby
🧒 child kid
👦 boy
👧 girl
🧑 person adult
👨 man
👩 woman
🧓 older person
👴 old man grandpa
👵 old woman grandma
👱 blond person
🧔 beard man
👨‍💻 man technologist developer computer
👩‍💻 woman technologist developer computer
🧑‍🎓 student graduate
🧑‍🏫 teacher
🧑‍⚕️ health worker doctor nurse
🧑‍🍳 cook chef
🧑‍🔧 mechanic
🧑‍🔬 scientist
🧑‍🎨 artist
👮 police officer
👷 construction worker
💂 guard
🕵️ detective
🤴 prince
👸 princess
🤵 tuxedo groom
👰 bride veil
🤰 pregnant
🎅 santa christmas
🦸 superhero
🧙 mage wizard
🧚 fairy
🧛 vampire
🧟 zombie
🙋 raising hand
🙅 no gesture
🙆 ok gesture
💁 tipping hand
🤷 shrug
🤦 facepalm
🙇 bowing
🚶 walking
🏃 running
💃 dancing woman
🕺 dancing man
👯 people bunny ears party
🧘 yoga meditation
🛌 in bed sleeping
👫 couple holding hands
💑 couple heart
👪 family
🗣️ speaking head
👤 bust silhouette user
👥 busts users group
🫂 people hugging
""",
    ("Hearts", "❤️"): """
❤️ red heart love
🧡 orange heart
💛 yellow heart
💚 green heart
💙 blue heart
💜 purple heart
🖤 black heart
🤍 white heart
🤎 brown heart
🩷 pink heart
🩵 light blue heart
🩶 grey heart
💔 broken heart
❤️‍🔥 heart on fire
❤️‍🩹 mending heart
❣️ heart exclamation
💕 two hearts
💞 revolving hearts
💓 beating heart
💗 growing heart
💖 sparkling heart
💘 heart arrow cupid
💝 heart ribbon gift
💟 heart decoration
💌 love letter
💋 kiss mark lips
😍 heart eyes
🥰 smiling hearts
😘 blowing kiss
🫶 heart hands
""",
    ("Gestures", "👋"): """
👋 waving hand hello bye
🤚 raised back of hand
🖐️ hand fingers splayed
✋ raised hand stop high five
🖖 vulcan salute
👌 ok hand perfect
🤌 pinched fingers
🤏 pinching small
✌️ victory peace
🤞 crossed fingers luck
🫰 hand index thumb crossed
🤟 love you gesture
🤘 rock on horns
🤙 call me shaka
👈 pointing left
👉 pointing right
👆 pointing up
🖕 middle finger
👇 pointing down
☝️ index pointing up
🫵 pointing at viewer you
👍 thumbs up like yes good
👎 thumbs down dislike no bad
✊ raised fist
👊 fist bump punch
🤛 left fist
🤜 right fist
👏 clapping applause
🙌 raising hands celebrate hooray
🫶 heart hands
👐 open hands
🤲 palms up together
🤝 handshake deal
🙏 folded hands please thanks pray
✍️ writing hand
💅 nail polish
🤳 selfie
💪 flexed biceps strong muscle
🦾 mechanical arm
👀 eyes look
👁️ eye
👂 ear
👃 nose
🧠 brain smart
🫀 anatomical heart
🦷 tooth
👅 tongue
👄 mouth lips
""",
    ("Animals", "🐶"): """
🐶 dog puppy
🐱 cat kitten
🐭 mouse
🐹 hamster
🐰 rabbit bunny
🦊 fox
🐻 bear
🐼 panda
🐨 koala
🐯 tiger
🦁 lion
🐮 cow
🐷 pig
🐸 frog
🐵 monkey
🐔 chicken
🐧 penguin
🐦 bird
🐤 baby chick
🦆 duck
🦅 eagle
🦉 owl
🦇 bat
🐺 wolf
🐗 boar
🐴 horse
🦄 unicorn
🐝 bee honeybee
🐛 bug caterpillar
🦋 butterfly
🐌 snail
🐞 lady beetle ladybug
🐜 ant
🕷️ spider
🐢 turtle
🐍 snake
🦎 lizard
🐙 octopus
🦑 squid
🦀 crab
🐠 tropical fish
🐟 fish
🐬 dolphin
🐳 whale
🦈 shark
🐊 crocodile
🐅 tiger
🐆 leopard
🦓 zebra
🦍 gorilla
🐘 elephant
🦛 hippopotamus
🦏 rhinoceros
🐪 camel
🦒 giraffe
🐕 dog
🐈 cat
🐓 rooster
🦜 parrot
🦚 peacock
🌵 cactus
🌲 evergreen tree
🌳 tree
🌴 palm tree
🌱 seedling plant
🍀 four leaf clover luck
🍁 maple leaf
🌸 cherry blossom flower
🌹 rose flower
🌻 sunflower
🌷 tulip
💐 bouquet flowers
""",
    ("Food", "🍔"): """
🍏 green apple
🍎 red apple
🍐 pear
🍊 orange tangerine
🍋 lemon
🍌 banana
🍉 watermelon
🍇 grapes
🍓 strawberry
🫐 blueberries
🍈 melon
🍒 cherries
🍑 peach
🥭 mango
🍍 pineapple
🥥 coconut
🥝 kiwi
🍅 tomato
🍆 eggplant
🥑 avocado
🥦 broccoli
🌶️ hot pepper chili
🌽 corn
🥕 carrot
🥔 potato
🍠 sweet potato yam
🥐 croissant
🍞 bread
🧀 cheese
🥚 egg
🍳 cooking fried egg
🥞 pancakes
🥓 bacon
🍗 poultry leg chicken
🍖 meat bone
🌭 hot dog
🍔 hamburger burger
🍟 french fries
🍕 pizza
🥪 sandwich
🌮 taco
🌯 burrito
🥗 salad
🍝 spaghetti pasta
🍜 ramen noodles
🍲 pot of food stew soup
🍛 curry rice
🍚 cooked rice
🍣 sushi
🍤 fried shrimp
🍦 ice cream
🍩 doughnut donut
🍪 cookie
🎂 birthday cake
🍰 shortcake
🧁 cupcake
🍫 chocolate
🍬 candy
🍿 popcorn
☕ coffee hot beverage tea
🍵 tea
🧃 juice box
🥤 cup straw soda
🍺 beer
🍻 cheers beers
🥂 champagne toast
🍷 wine
🥃 whisky
🍸 cocktail
🧊 ice
🍽️ fork knife plate
""",
    ("Objects", "💡"): """
⌚ watch
📱 mobile phone
💻 laptop computer
⌨️ keyboard
🖥️ desktop computer
🖨️ printer
🖱️ computer mouse
💾 floppy disk save
💿 cd disc
📷 camera
🎥 movie camera
📺 television tv
📻 radio
🎧 headphones
🎤 microphone
🔋 battery
🔌 plug electric
💡 light bulb idea
🔦 flashlight
🕯️ candle
💸 money wings
💵 dollar banknote
💰 money bag
💳 credit card
💎 gem diamond
🔧 wrench
🔨 hammer
🛠️ tools
⚙️ gear settings
🔩 nut bolt
🧲 magnet
🔫 water pistol
💣 bomb
🔪 knife
🛡️ shield
🔑 key
🗝️ old key
🔒 locked
🔓 unlocked
🚪 door
🛏️ bed
🛋️ couch
🚿 shower
🧹 broom
🧺 basket
🧻 toilet paper
🎁 gift present
🎈 balloon
🎉 party popper tada
🎊 confetti
🏆 trophy winner
🥇 gold medal first
⚽ soccer football
🏀 basketball
🎮 video game controller
🎲 dice
🎯 bullseye target
🎵 music note
🎸 guitar
📚 books
📖 open book read
📝 memo note write
✏️ pencil
🖊️ pen
📎 paperclip
📌 pushpin pin
📍 round pin location
✂️ scissors
📁 folder
📂 open folder
📅 calendar date
📈 chart increasing
📉 chart decreasing
📊 bar chart
📋 clipboard
🗑️ wastebasket trash
📦 package box
✉️ envelope email
📧 e-mail
📞 telephone
🔔 bell notification
🔍 magnifying glass search
🧭 compass
⏰ alarm clock
⏳ hourglass
🚀 rocket launch
✈️ airplane
🚗 car
🚌 bus
🚲 bicycle
🏠 house home
🏢 office building
🌍 globe earth africa europe
☀️ sun
🌙 moon
⭐ star
🌟 glowing star
⚡ lightning
🔥 fire lit
💧 droplet water
🌈 rainbow
☔ umbrella rain
❄️ snowflake
""",
    ("Symbols", "✅"): """
✅ check mark button done yes
✔️ check mark
❌ cross mark no wrong
❎ cross mark button
➕ plus
➖ minus
➗ divide
✖️ multiply
❓ question mark
❗ exclamation mark
‼️ double exclamation
⁉️ exclamation question
💯 hundred points perfect
🔴 red circle
🟠 orange circle
🟡 yellow circle
🟢 green circle
🔵 blue circle
🟣 purple circle
⚫ black circle
⚪ white circle
🟥 red square
🟩 green square
🟦 blue square
⬛ black square
⬜ white square
🔶 orange diamond
🔷 blue diamond
⚠️ warning
🚫 prohibited no
⛔ no entry
♻️ recycle
✳️ eight spoked asterisk
❇️ sparkle
✨ sparkles
💫 dizzy star
💥 collision boom
💢 anger symbol
💤 zzz sleep
💬 speech balloon chat
💭 thought balloon
🗯️ anger bubble
🆗 ok button
🆕 new button
🆓 free button
🆒 cool button
🆙 up button
🔝 top arrow
🔜 soon arrow
⬆️ up arrow
⬇️ down arrow
⬅️ left arrow
➡️ right arrow
↩️ return left arrow
🔄 arrows counterclockwise refresh
🔁 repeat
▶️ play
⏸️ pause
⏹️ stop
⏩ fast forward
⏪ rewind
🔀 shuffle
🔊 speaker loud
🔇 muted
📶 signal bars
♾️ infinity
©️ copyright
®️ registered
™️ trade mark
#️⃣ hash keycap
🔢 numbers 1234
ℹ️ information
🅰️ a button blood
🅱️ b button
♈ aries zodiac
☮️ peace
☯️ yin yang
✝️ cross christian
☪️ star crescent islam
🕉️ om
✡️ star of david
""",
    ("Flags", "🏳️"): """
🏁 chequered flag finish race
🚩 triangular flag red
🏳️ white flag
🏴 black flag
🏳️‍🌈 rainbow flag pride
🇳🇬 nigeria ng
🇬🇭 ghana gh
🇰🇪 kenya ke
🇿🇦 south africa za
🇪🇬 egypt eg
🇲🇦 morocco ma
🇪🇹 ethiopia et
🇨🇲 cameroon cm
🇸🇳 senegal sn
🇨🇮 cote d'ivoire ivory coast ci
🇺🇸 united states usa us america
🇨🇦 canada ca
🇲🇽 mexico mx
🇧🇷 brazil br
🇦🇷 argentina ar
🇬🇧 united kingdom uk gb britain
🇮🇪 ireland ie
🇫🇷 france fr
🇩🇪 germany de
🇪🇸 spain es
🇮🇹 italy it
🇵🇹 portugal pt
🇳🇱 netherlands nl
🇧🇪 belgium be
🇨🇭 switzerland ch
🇸🇪 sweden se
🇳🇴 norway no
🇵🇱 poland pl
🇺🇦 ukraine ua
🇷🇺 russia ru
🇹🇷 turkey tr
🇸🇦 saudi arabia sa
🇦🇪 united arab emirates uae ae
🇮🇳 india in
🇨🇳 china cn
🇯🇵 japan jp
🇰🇷 south korea kr
🇮🇩 indonesia id
🇵🇭 philippines ph
🇦🇺 australia au
🇳🇿 new zealand nz
🇪🇺 european union eu
🇺🇳 united nations un
""",
}

EMOJI_CATEGORIES = []  # [(name, icon, [(emoji, keywords), ...]), ...]
for (_name, _icon), _block in _EMOJI.items():
    _entries = []
    for _line in _block.strip().splitlines():
        _ch, _, _kw = _line.strip().partition(" ")
        _entries.append((_ch, f"{_name.lower()} {_kw}"))
    EMOJI_CATEGORIES.append((_name, _icon, _entries))

SYMBOL_GROUPS = [
    ("General", "° © ® ™ § ¶ • · … † ‡ ‰ ′ ″ № ℃ ℉ ‽ ¡ ¿ « » ‹ › “ ” ‘ ’ „ – — ✓ ✗ ✔ ✘ ★ ☆ ♥ ♦ ♣ ♠ ♪ ♫ ☐ ☑ ☒ ⌘ ⌥ ⇧ ⏎ ⌫"),
    ("Currency", "€ £ ₦ $ ¢ ¥ ₹ ₩ ₽ ₺ ₱ ₵ ₿ ¤ ₣ ₴ ₸ ₪ ₫ ฿"),
    ("Math", "± × ÷ ≈ ≠ ≤ ≥ ∞ √ ∛ ∑ ∏ ∫ ∂ ∆ ∇ ∈ ∉ ∩ ∪ ⊂ ⊃ ⊆ ⊇ ∅ ∀ ∃ ¬ ∧ ∨ ⊕ ∝ ∠ ⊥ ∥ ≡ ≅ ∼ ‰ ½ ⅓ ⅔ ¼ ¾ ⅛ ⁰ ¹ ² ³ ⁴ ⁿ ₀ ₁ ₂ ₃"),
    ("Arrows", "→ ← ↑ ↓ ↔ ↕ ⇒ ⇐ ⇑ ⇓ ⇔ ↗ ↘ ↙ ↖ ↩ ↪ ⟶ ⟵ ➜ ➔ ▲ ▼ ◀ ▶ △ ▽"),
    ("Greek", "Α Β Γ Δ Ε Ζ Η Θ Λ Ξ Π Σ Φ Ψ Ω α β γ δ ε ζ η θ ι κ λ µ ν ξ π ρ σ τ φ χ ψ ω"),
    ("Latin", "á à â ä ã å æ ç é è ê ë í ì î ï ñ ó ò ô ö õ ø œ ß ú ù û ü ý ÿ Á À Ä É È Ñ Ó Ö Ú Ü ẹ ọ ṣ Ẹ Ọ Ṣ"),
    ("Shapes", "■ □ ▪ ▫ ● ○ ◆ ◇ ◉ ◎ ▢ ▣ ◐ ◑ ◢ ◣ ◤ ◥ ░ ▒ ▓ █ ─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼"),
]
