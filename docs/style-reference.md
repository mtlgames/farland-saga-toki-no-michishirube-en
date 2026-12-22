# Style reference - Farland Saga: Toki no Michishirube

Tone: a light, talky 1990s comedy RPG, spoken aloud (every line is voiced), that turns sincere from day 12. Jokes land
in the last words of a box; serious lines are short and plain. Names are proposals until `glossary.md` has them.

## House rules

- Honorifics stay, hyphenated (Alice-chan, McDougal-san). Western name order, no macrons, full words.
- "Full words" means no shortened names or terms to fit the box. Voice spellings (ain't, ya, gonna, 'em) are allowed only where
  the voice table lists them.
- `...` for ・・・, `!?` for ！？. A box of dots only: `.....`. Sound effects `*Slam!*`. Thoughts and asides in （ ） stay in ( ).
- A box holds 3 lines of 194 px, about 120 letters. Test with `python -X utf8 tools/batches.py fit "text" --box dialogue`.
- Stammer = first letter twice at most (W-What). Only Duma stammers more, and McDougal when caught (4078, 4080).
- Parents are "Papa" and "Mama" for every child (Alice, Karin, Lulu): パパ / ママ. サーラ says 親父 = "my old man", softened to "my father"
  only when she is grieving. McDougal's 母さん is his late wife: "my dear", never "Mother".
- 魔物 and モンスター are both "monster"; デーモン is "demon".

## Voice table

| Character | JP markers | English devices |
|---|---|---|
| Karin | ボク with girlish わよ / のよ / もん; えへへ; stretched あーもう; orders everybody about; キミ to Al | Tomboy talk: contractions, "you guys", "you bet", "no way", "c'mon". Fires off rhetorical questions ("What's THAT supposed to mean!?"). Capitals on one stressed word when angry. Never ladylike words, never swears. Serious lines drop all of this: short sentences, "..." |
| Karin narrating (16066-16075, 16107-16108) | Plain past, no exclamation | Past tense, simple sentences, no slang |
| Al | 僕; です / ます to everyone but Karin; あ、あの; ご、ごめんなさい | Opens with "Um," or a one-letter stammer; "I think", "maybe", "if that's all right"; trails off in "..."; apologises. To Karin looser, with contractions. When protecting someone: no hedges, short commands (1163, 7106). From day 16, when the knowledge speaks (16019), full calm sentences without "um" |
| Alice | Polite です / ます; ワクワク; innocent questions; plain わ / の to Papa and Radish | Complete, tidy sentences; "please", "oh my", "I'm afraid"; no slang. Takes figures of speech literally and is sincerely grateful for the obvious. To Papa: blunt short orders, "Papa!" as a whole sentence |
| Sarah | あたい; ぜ / だよ / じゃん / じゃねえ; うふふふ at Al | Drops subjects ("Sounds fun."), "ain't", "ya", "gonna", "buddy"; threatens cheerfully; "damn" at most. With Al she purrs: stretches his name ("Aaal...") and teases. Day 15-17 grief: same plain words, no "ain't", unfinished sentences |
| Radish | ですぅ, or です stuck on a plain verb (わかったです, 見たです); ですの; はいです | Adds a tag that repeats the verb: "I did!", "it is!", "she was, she was!"; stretches the last vowel when upset ("Alice-chaaan!"). Never sarcastic. In 5023-5030 and 17040-17041 the tags vanish: plain, quiet, polite |
| Sophia | Adult わね / のよ / かしら; teasing ふーん, あら | "My, my", "I wonder", "you know"; dry understatement; calls Karin "Karin-chan". To Lulu: gentle and firm. To T.T. before day 16: clipped, cold, no softeners. From 16086: warm, "dear" for あなた |
| Lulu | Own name for "I"; モン; ～の; stretched どぉ | "Lulu's not a kid!"; short clauses joined by "and"; "you know what?", "'cause". No hard words |
| T.T. | 俺; smooth だよ / さ; self-praise (ナイスガイ); dramatic poses | Suave radio-host patter: "my dear Karin-chan", maxims about handsome men, a slow build and then a pratfall. As Guildmaster: short, exact, no jokes. To Sophia: the patter breaks, he repeats himself |
| Gaston | 俺; ねェ / やがる / だろ; お前さん; clumsy へ、へい to T.T. | "ain't", "ya", "'em", "Look,", "Listen up"; explains in blunt numbered steps; grumbles in half sentences. To T.T.: "Y-Yes, Boss". To rich clients: stiff and overpolite |
| Thorn | 俺 (to himself), 私 (formal); no fillers; 君, お前たち, 貴様 (to Duma) | About ten words a sentence at most, statement form even for questions of pain; few contractions; no exclamation marks before 17127 except the shock in 12117. Pauses as "..." |
| Duma | Doubled syllables, commas inside words, wrong words then corrected, ends in なんだな; ゲッゲッ | Repeats the first letter two or three times; commas and "..." break phrases every two to four words; drops "the" and "is"; ends with "it is." or "yes."; laughs "Geh heh...". He is slow, not stupid: the threat stays clear |
| Alvis | 我 / 私, 汝, ぬ, なり; 人間風情 | No contractions; "shall", "naught", verbs of judgement; inverted order now and then ("Never shall I..."). "Mere humans" for 人間風情, "you who trespass" for 汝ら. No thee or thou. On day 17 he sneers: "Heh heh heh", "fools" |
| McDougal | 私; うむ / のだ; wails はうぅ; stiff formality | Pompous full sentences ("I am McDougal"), "Hmm. Indeed.", then collapses into a wail ("Ohhh..."). To Alice pleading. From 5190 to Karin humble: "please", "I ask you" |
| Muscle Pops | 毎度 roars, stretched ぬおおっ; わたし / ワシ; 美 | Pro-wrestler barker: "WELCOOOME!", "Bwa ha ha!", beauty and steel in every pitch. To Sarah (17016-17035) kind and fatherly. Drunk past self: slurs, "yours truly", "who the hell're you" |
| Shop Gal | ～わよん, あら, stretched いらっしゃいませぇ | "hon", sing-song "Welcooome!", sweet voice around a blackmail or a sales pitch |
| Innkeeper | Calm だよ / さ, やあ | Friendly bartender: "Hey there", "Take care now". One plain sentence at a time |
| Waitress | Perfect service keigo | Scripted politeness that ignores all chaos: "And may I take your order?" |
| Cook | Japanese full of loud English, kana and katakana mixed, デース | Capitalised shouts, "ME" for "I", no articles, "ya hear", stretched vowels ("Oh my GAAAD!"). An invented accent of nowhere: do not aim it at a real nationality |
| Elizabeth | ザマス / ザマしょ, あーた, あたくしの可愛い | Grande dame: "simply", "ever so", "I dare say", "my darling Catherine-chan" every time. One breathless sentence; オホホ = "Oh ho ho ho!" |
| Announcer | Loan-word DJ patter: イェイ, サンキュウ, 行ってみよー | "Yeah!", "Aaall right!", "Thaaank you!", "Let's go!"; nicknames for each contestant; flat for one line when things fail (9070 "Somebody throw that out.") |
| Jean | ボク; tearful, polite; then boastful | Whimpers "I-I", "Miss, save me!"; as kills mount: exclamations about his own genius; after the battle earnest and tidy |
| Blacksmith | ねぇ / しねぇ, breathless | Rough and short of breath: "ain't", "heh", pauses between phrases |
| Old Guildmaster | ワシ / ジャ / のぅ, ホッホッホ | "eh?", "my pretty", "ye", "Ho ho ho!"; coos his pets' names and then shrieks |
| Thugs, Punks, Thief, Sleepless Thug | てめぇ, ねェ, ひっひっひ | "ya", "ain't", "you brat", leering drawl ("Now whadda we do with ya?"). Thug B of day 2 turns into a courteous explainer (2267-2270) |
| Sailor, Crewman, townspeople | Neutral casual | "Yeah, I saw her." Plain, one idea per sentence |
| Kashim, Nora | Urgent; Nora ね / よ | Kashim: orders only. Nora: soft whole sentences, "sweetheart" is too much, use "Karin" |
| Viper (Girl of Memory) | ボク, bright | Same tomboy diction as Karin, a little younger, so that the likeness is heard |
| Sarah's Father | 私; excited scholar | Educated, tender, then feverish |

ボク cannot be translated, but two lines depend on it. Render the remark as "talk like a boy" both times (6039, 12047) and let the
diction above prove it.

## Forms of address

| Speaker | To or about others |
|---|---|
| Karin | Al, Alice, Sarah, Gaston: bare name. Radish-san until day 6, then Radish. Sophia-san. Lulu-chan, bare in 15205. Uncle T.T. Jean-kun. McDougal-san. Thorn-san from day 12. Innkeeper by title. Muscle Pops: "mister"; "the weapon shop man" |
| Al | Karin, Alice: bare. Sarah-san, Radish-san, Sophia-san, Lulu-chan, Thorn-san, T.T.-san, Gaston-san, McDougal-san |
| Alice | Karin-san, Al-san, Sarah-san, Sophia-san, Lulu-chan, T.T.-san; Radish bare to her face, Radish-san in 5006-5012; Papa. Adds さん to things: lost child, ghost ("Ghost-san") |
| Sarah | Everyone bare. Muscle Pops, McDougal and T.T.: "old man" or "pops" |
| Radish | Alice-chan, Lulu-chan; everyone else -san, also creatures: Cat-san, Bat-san, Ghost-san, Kidnapper-san |
| Sophia | Karin-chan, Al-kun, Gaston-san, Lulu. T.T. is "him", "that idiot", "you"; bare T.T. when afraid for him (13075); "dear" from day 17 |
| Lulu | Mama; T.T. is "Uncle", then Papa (17066) |
| T.T. | Karin-chan, Alice-chan, Al-kun, Jean-kun, Lulu-chan (bare in 17061), Gaston, Sophia, McDougal-san (氏 too), "Chief" for 親方 |
| Gaston | Boss (T.T.). Karin is "you", "missy" for 小娘; Al "the kid", "pal" for 兄ちゃん. McDougal-san, Elizabeth-san |
| McDougal | Alice; Karin-san; "my dear" to his dead wife |
| Muscle Pops | "young lady", "ma'am" for 奥さん, Al-kun |
| Innkeeper | Alice-chan, Sarah-chan, Al-kun, Lulu-chan |
| Thorn | "boy" for 少年, "you"; names only Viper (12130, 16105), Alvis, Duma and, once, Al (17115; again in 17220) |
| Alvis | "mortals", "sinners", "girl" for 少女 |

## Running gags and fixed renderings

| Gag | Ids | Rendering |
|---|---|---|
| おじさん against おにーさん | 1053-1072, 2011-2031, 5135, 11028, 11043-11048 | One word must do everything: "Uncle". T.T. demands "big bro". Lulu's おじちゃん is also "Uncle". Gaston: "'Uncle' this, 'Uncle' that..." |
| Al wakes at the wrong moment | 8077, 15008-15009, 17177 | Always "Um... good morning." |
| Waking after a fall | 8046, 15001 | "...I'm alive." |
| Gaston offers a job | 1147, 2066, 3065, 4101, 5041 | Last sentence always "Well? You taking it?" |
| Al says sorry | 1138, 2071, 3098, 5105, 8130, 15168 | "S-Sorry..." |
| Men should be men | 2070, 3128, 8020, 15167 | "A man doesn't..." or "if you're a man" |
| "I'm a lady" | 2249, 2256, 3097 | "lady" each time |
| パパは心配性 | days 2-6, 9 | McDougal: dignity first, wail second |
| Judges in fixed order | 9032-9084 | T.T. purrs / McDougal "Hmm. Indeed." / Al "....." |
| Muscle Pops' age | 6043, 6048, 15052 | "I'm only 33!" and "only 25" |
| Shop Gal's name | 9045-9051 | 9047 "this name you put down. Is this really the one you want?" Don't say the name before 9049 "Shooop Gal!" She never gives another |
| Innocent passer-by | 4078, 5143 | "ordinary citizen", "ordinary, upstanding nice guy" |
| Marry me | 3145, 3176, 4005, 9111, 13005-13010 | Sarah purrs, Al panics, Karin fumes |
| ホッ | 6090, 13009-13010 | "Phew..." and Sarah: "What's with the 'phew'!?" |
| Al is not listened to | 10124, 15155-15167 | His mild "I did say..." stays mild |
| Duma's wrong word | 12106, 14007 | "Kill me... no. Kill YOU." / "morals... no. Morons." |
| 百人力 | 2284, 8144 | "as good as a hundred men" |
| と、言うわけ | 2226, 3076, 6076, 6102, 10037, 10099 | "...So that's the story." It cuts from a problem to its telling; keep it short |

## Shared pictures: one English text for several speakers

These lines are drawn from one picture, so choose words that suit everyone who says them.

| Picture | Also said by or in | Proposed English |
|---|---|---|
| 1004 はっ！？, 1161 ハッ！？ | T.T. 13053; Sophia 15181 | Huh!? (15181, a gasp: "Ah!?") |
| 1106 え？ | Karin, Alice, Sarah | Huh? |
| 1116 何ですか？ | Al, Karin, Alice | What is it? |
| 1128 うん・・・ | Karin, Al, Sarah | Yeah... |
| 1136 すみません・・・ | Al says sorry; Alice asks for attention 4072 | Um, sorry... |
| 1138 ご、ごめんなさい | Al throughout | S-Sorry... |
| 2051 うっ・・・ | Karin is stumped; Sophia sobs 16093 | Ngh... |
| 2099 と言いますと？ | Karin | Meaning...? |
| 2206 ごめんなさい・・・ | Alice, Karin | I'm sorry... |
| 2222 どうしたんですか？ | Al, Alice, Radish | What's wrong? |
| 3008 はい？ | Karin; Al 3144; Sarah and Radish 15080 | Excuse me? (meek Al, 3144: "Um, yes?") |
| 3010 えええぇ〜〜〜〜！？ | All, twice | WHAAAAAT!? |
| 3102 はい・・・ | Al to Karin; McDougal to Alice 4082 | Yes, ma'am... |
| 3112 ええっ！？ | Everyone | What!? |
| 5016 そんな・・・ | Karin, Al | Oh, no... |
| 5045 パパ！？ | Alice; child Karin 7089 | Papa!? |
| 8046 ・・・生きてる | Karin, day 8 and day 15 | ...I'm alive. |
| 12110 やった！ | Karin, Sarah, Muscle Pops | Yes! |
| 13002 ええ・・・ | Al, Sophia, Alice | Yes... |
| 13007 そ、そうだったんですか！？ | Al, twice | I-Is that right!? |

## Example pairs

| Id | Speaker | JP | EN |
|---|---|---|---|
| 1005 | Karin | いっやーーっ！チカン！/変態ーーっ！！ | EEEEEK! Groper! PERVEEERT!! |
| 1036 | Cook | ファーック！！ミーのオ店で食/い逃げとハ、グッドな度胸デー/ス！ | FAAACK!! You dine and dash at ME restaurant!? You got GOOD guts, ya hear! |
| 1050 | T.T. | 消えよう。花びらの露のように/夜明けの光と共に消えよう… | I shall vanish. Like the dew upon a petal, I shall vanish with the light of dawn... |
| 1059 | T.T. | おにーさんと呼べ、おにーさん/と | Call me "big bro." You hear me? Big bro. |
| 1060 | Karin | だって、/Ｔ．Ｔ．おじさんでしょ？ | But you ARE Uncle T.T., aren't you? |
| 2070 | Gaston | お前なぁ、男ならもうちっと自/分の意志をはっきり出せよ | Look, pal. If you're a man, speak up a little and say what YOU want, would ya? |
| 2171 | Radish | そう言えば、大きな風呂敷包み/背負ってたです | Come to think of it, she had a great big bundle on her back, she did! |
| 2172 | Karin | ・・・（そこで変だと気付きな/さいよ） | ...(And THAT didn't strike you as odd!?) |
| 2271 | Karin | そこっ！悪人と馴れ合わない！ | Hey, you! No making friends with the bad guys! |
| 3083 | Gaston | あのな、迷子ってのは、居場所/がわからないから、迷子って言/うんだ | Look. We call a kid "lost" 'cause nobody knows where the kid is. |
| 3084 | Alice | そう言えばそうですね | Oh my, now that you mention it, that is quite true. |
| 3101 | Karin | 覗いたら殺すわよ | Peek and you're dead. |
| 3113 | Sarah | あたいに勝ったら、あたいを好/きなようにしていいよ。 | Beat me, and ya can do whatever ya like with me. |
| 4080 | McDougal | だだだだから私はアリスのパパ/ではないと言うのに | Th-Th-That is what I am telling you! I am NOT Alice's papa! |
| 4117 | Elizabeth | あの子ったら、小さい頃から病/弱だったから心配ザマス。 | She has been ever so sickly since she was tiny. I am simply sick with worry! |
| 5173 | Alice | ラディッシュの・・歌・・・聞/きたかっ・・た・・・ | I wanted... to hear... Radish... sing... |
| 5202 | Karin | アリスはボクらの仲間なんだか/ら、互いに守り合うのは当たり/前でしょ！？ | Alice is one of us! Of course we're gonna look out for each other! |
| 6039 | Thorn | ソーンだ。それから、女の子が/『ボク』なんて言うもんじゃな/い | Thorn. And a girl should not go around talking like a boy. |
| 7094 | Karin (child) | パパとママを殺さないでェッ！ | Don't kill my papa and mama!! |
| 8107 | T.T. | ど、どういうことだ？あの時君/は、必ず帰って来るから待って/いてくれと・・・ | W-What do you mean? Back then, you said you'd come back for sure, so wait for you... |
| 8108 | Sophia | 何を言ってるの！？私は、そん/なことを言った憶えはなくてよ | What are you talking about!? I don't recall ever saying such a thing. |
| 9053 | Shop Gal | あたしに投票しないと、ハーブ/を値上げするわよん | If you don't vote for me, hon, the price of herbs is going up! |
| 10060 | Jean | 強いっ！/ああっ、ボクは何て強いんだ！/自分の才能が恐ろしいっ！！ | So strong! Ahh, how can I be so strong!? My own talent terrifies me!! |
| 12047 | Thorn | 君のように、自分のことを『ボ/ク』と呼び、元気で明るかった | Like you, she talked like a boy. She was lively, and bright... |
| 12053 | Viper | だから・・ソーンが探している/ところへ、ボクも一緒に連れて/いって！ | So... that place you're looking for, Thorn? C'mon, take me there with you! |
| 14007 | Duma | 無駄なこと・・・ま、まだわか/らない？お、お前たち、カバ・/・違う、バカ | No use... S-S-Still, don't get it? Y-You lot are, morals... no. Morons. |
| 15195 | Sophia | 訳は聞かないで。でも・・・も/し、私を想い続けていてくれる/なら・・・お願い、８年待って | Don't ask me why. But... if you'll go on loving me... then please, wait eight years. |
| 16049 | Alvis | 我は、時の守護天使アルヴィー/ス。全ての時と空間を監視する/者・・・ | I am Alvis, guardian angel of time. I am he who watches over all time and space... |
| 16103 | Sophia | バカね・・・あなた、最初から/あの子の父親よ・・・ | You fool... You've been her father from the very start... |
| 17062 | Lulu | ルル、子供じゃないモン！ | Lulu's not a little kid! |
| 17158 | Sarah | あ、あんた・・/やっぱりアルじゃない！返せ！/アルを返せよーーーーっ！！ | Y-You... You're not Al after all! Give him back! Give Al BAAACK!! |
| 17206 | Thorn | さらばだ、我が旧き友よ・・も/う、二度と会うことはあるまい | Farewell, my old friend... We shall never meet again. |
| 17220 | Thorn | なぜなら、今や君は、アルと言/う一人の人間なのだから・・・ | For you are now a human being, a man named Al... |

## Flat and corrected

| Id | JP | Flat | Corrected | Why |
|---|---|---|---|---|
| 2230 | えへへ・・・港にある大きい倉/庫ですの | Hehe... It's the big warehouse at the harbor. | Eheheh... It's the great big warehouse down by the harbor, it is! | Anyone could say the flat one; the verb tag is Radish |
| 3003 | 相手が誰だろうと、ギルドの規/定価格は変わらねぇの。 | The Guild's fixed prices do not change, regardless of the client. | Don't matter who's asking. Guild rates are Guild rates, and they ain't changing. | A rulebook became a man leaning on his counter |
| 4009 | もしかして、妬いてる？ | Are you jealous, perhaps? | Ohh? Don't tell me you're jealous. | Sarah teases; the bait needs a drawl for 4010 to explode |
