"""Content of the Version-B (teaching) deck and the 5-speaker script.

One source of truth: both build_slides_b.py (deck + speaker notes) and
build_script.py (printable script PDF) read this file.

Timing is 20 minutes for five speakers. The spoken text is written for a pace
of about 110 words per minute — the middle of the group's 100–120 wpm range —
so each slide carries roughly `seconds × 1.83` words.

    Speaker 1  opening + closing   4 min   slides 1-2, 18-20
    Speaker 2  question 1          4 min   slides 3-6
    Speaker 3  question 2          4 min   slides 7-10
    Speaker 4  question 3          4 min   slides 11-14
    Speaker 5  question 4          3 min   slides 15-17

`say`      = the words to say out loud
`graph`    = how to describe the chart while pointing at it
`cn`       = one line in Chinese explaining what the slide is doing
`takeaway` = the sentence printed at the bottom of the slide
"""

PART = {
    1: {"who": "Speaker 1", "role": "Opening and closing",
        "slides": "1–2 and 18–20", "clock": "0:00–2:00, 18:00–20:00", "minutes": 4.0},
    2: {"who": "Speaker 2", "role": "Question 1 — who supplies the market",
        "slides": "3–6", "clock": "2:00–6:20", "minutes": 4.3},
    3: {"who": "Speaker 3", "role": "Question 2 — market segments",
        "slides": "7–10", "clock": "6:20–10:40", "minutes": 4.3},
    4: {"who": "Speaker 4", "role": "Question 3 — predicting the price",
        "slides": "11–14", "clock": "10:40–14:40", "minutes": 4.0},
    5: {"who": "Speaker 5", "role": "Question 4 — association rules",
        "slides": "15–17", "clock": "14:40–18:00", "minutes": 3.3},
}

SLIDES = [
    # ------------------------------------------------------------------ 1
    dict(n=1, part=1, kind="title", seconds=20,
         title="Hong Kong's Short-Term Rental Market",
         subtitle="Who rents it out, what it costs, and what makes a listing expensive",
         cn="開場：自我介紹＋一句話講題目。不要讀團隊名單，讓它留在畫面上。",
         say=["Good morning everyone. We are group five.",
              "Our topic is the short-term rental market in Hong Kong. That is the Airbnb market.",
              "In the next twenty minutes we will ask three simple questions, and show you what "
              "the data actually says."]),

    # ------------------------------------------------------------------ 2
    dict(n=2, part=1, kind="points", seconds=100,
         title="Why this topic, and where the data comes from",
         points=["Hong Kong housing is expensive, and every short let is one home less",
                 "Hong Kong has no register of short-term rentals",
                 "So the market can only be seen through platform data"],
         stats=[["6,614", "listings"], ["1,533", "hosts"],
                ["2.41 M", "calendar days"], ["122,715", "reviews"]],
         cn="背景＋資料來源。講完三個問題就交棒給第二位。",
         say=["First, why this topic.",
              "Hong Kong has very expensive housing. And every flat that is rented to tourists for "
              "a few nights is a flat that is not rented to a family. That is the policy worry.",
              "But here is the problem for anyone who wants to study it. Hong Kong has no register "
              "of short-term rentals. The government does not publish a list of them.",
              "So the only way to see this market is through the platforms themselves.",
              "We used one public snapshot from Inside Airbnb, taken on the twentieth of "
              "September.",
              "It has 6,614 listings from 1,533 hosts. It also has two point four million daily "
              "calendar records, and about 122,000 guest reviews.",
              "It is a lot of data, but it is simple data: what is listed, where it is, how much "
              "it costs, and whether the calendar is open.",
              "With that, we asked three questions. Who supplies the market? Is it one market, or "
              "several? And what drives the price?",
              "Each question needs a different technique, and each one is handled by one of us.",
              "To start with question one, I will hand over to [Name 2]."],
         handover="[Name 2] takes over for Question 1."),

    # ------------------------------------------------------------------ 3
    dict(n=3, part=2, kind="question", seconds=30,
         title="Question 1: who is really renting out Hong Kong?",
         points=["People imagine a family renting out a spare room",
                 "We tested that idea against the data"],
         cn="第一題開場：先建立大家的刻板印象（民宿），下一頁再打破它。",
         say=["Thank you. Question one.",
              "When people hear Airbnb, they usually imagine a family renting out a spare room, "
              "to earn a little extra money. That is the picture in the news, and it is the "
              "picture in most policy discussions.",
              "We tested it. And the data says something quite different."]),

    # ------------------------------------------------------------------ 4
    dict(n=4, part=2, kind="stats", seconds=90,
         title="The average hides the truth",
         stats=[["1,533", "hosts"], ["6,614", "listings"],
                ["63%", "of listings come from hosts with 10+ listings"],
                ["344", "listings under a single account"]],
         cn="重點數字是 63%。344 是最好用的對比：那不是民宿，是酒店。",
         say=["Here are the basic numbers.",
              "1,533 hosts share 6,614 listings. On average, that is about four listings per "
              "host. Four sounds small.",
              "But the average hides the real picture.",
              "63 per cent of all listings belong to hosts who hold ten or more listings. So most "
              "of this market is not small hosts at all. In absolute terms, that is about four "
              "thousand listings controlled by large operators.",
              "And the single largest account holds 344 listings.",
              "Let me put that in context. 344 listings is not a spare room. That is a hotel, "
              "listed on a home-sharing platform, with one person deciding the price of every "
              "room.",
              "We should also show the other side. 43 per cent of all listings have never "
              "received a single review.",
              "So one part of the market is large and professional, and another part is barely "
              "used at all."],
         takeaway="The market is professional, not peer-to-peer."),

    # ------------------------------------------------------------------ 5
    dict(n=5, part=2, kind="graph", seconds=100, image="fig03_host_concentration.png",
         title="A few operators own most of the market",
         points=["Left: listings grouped by how many the host owns",
                 "Right: share of the market taken by the top hosts"],
         graph=["Start on the left. Each bar is a group of hosts, grouped by how many listings "
                "they have.",
                "The first bar is hosts with one listing; then two; then three to four; and so on, "
                "up to a hundred or more.",
                "Now look at the far right. The tallest bar is hosts with a hundred or more "
                "listings — almost two thousand listings belong to that one group.",
                "On the right, the red line is the cumulative share of the market. The dotted "
                "straight line is what an equal market would look like.",
                "The red line rises very fast, then flattens. That fast rise means the first few "
                "per cent of hosts already cover about forty per cent of all listings."],
         cn="指著左圖的最右一根柱（100+），再指右圖紅線的急速上升段。",
         say=["This chart is the evidence.",
              "On the left, we group hosts by how many listings they have. The first bar is hosts "
              "with one listing, then two, then three to four, and so on.",
              "Look at the far right. The tallest bar is hosts with a hundred or more listings. "
              "Almost two thousand listings belong to that single group.",
              "On the right, the red line shows the cumulative share of the market. The dotted "
              "line is what a fair, equal market would look like.",
              "Our line rises very fast and then flattens. If the market were equal, our red line "
              "would sit on top of the dotted line. It does not.",
              "That fast rise means the first few per cent of hosts already cover about forty per "
              "cent of all listings. The top one per cent alone hold 36 per cent.",
              "So this is not a long tail of small hosts. It is a small number of operators, and "
              "then a very long tail."],
         takeaway="Not a spare-room economy: 63% of listings come from hosts with ten or more."),

    # ------------------------------------------------------------------ 6
    dict(n=6, part=2, kind="stats", seconds=40,
         title="And it is concentrated in three districts",
         stats=[["78%", "of listings sit in three districts"],
                ["Yau Tsim Mong", "2,618 listings"],
                ["Wan Chai", "1,408 listings"],
                ["Central & Western", "1,137 listings"]],
         cn="把「地理集中」和「房屋壓力最大」扣在一起，一句話講完，交棒。",
         say=["And it is concentrated in space as well.",
              "78 per cent of all listings are in just three districts: Yau Tsim Mong, Wan Chai, "
              "and Central and Western.",
              "Those are also the three most expensive districts for housing in Hong Kong. So the "
              "short-term rental supply sits exactly where housing pressure is highest. That is "
              "the part that matters for policy.",
              "I will hand over to [Name 3] for question two."],
         takeaway="The supply sits where housing pressure is highest."),

    # ------------------------------------------------------------------ 7
    dict(n=7, part=3, kind="question", seconds=30,
         title="Question 2: is this one market, or several?",
         points=["If every listing were the same, one average would be enough",
                 "We let the algorithm group them, with no labels"],
         cn="第二題：說明「沒有標準答案」的分群是什麼，用一句話比喻。",
         say=["Thank you. Question two.",
              "If every listing were basically the same, then one average price would describe "
              "the whole market, and we would be finished.",
              "We tested whether that is true.",
              "We used clustering. We gave the algorithm no labels and no target. We only asked it "
              "to put similar listings together."]),

    # ------------------------------------------------------------------ 8
    dict(n=8, part=3, kind="graph", seconds=110, image="figB1_segments.png",
         title="Five kinds of listings",
         points=["Bar length = share of the market",
                 "Text beside each bar = typical price and typical reviews"],
         graph=["Each bar is one group. The length of the bar is its share of the market.",
                "The text next to each bar gives the typical nightly price and the typical number "
                "of reviews.",
                "Read from the bottom: the red bar is a third of the market at 177 dollars; the "
                "big bar above it is 41 per cent at about 600; the top bar is a small group of "
                "whole flats at over 1,500."],
         cn="這頁只講「長度＝市佔、旁邊文字＝價格」。紅色兩條是重點。",
         say=["We tried two groups, then three, then four, up to eight. We compared how clean the "
              "groups were, and five groups gave the clearest separation.",
              "This chart shows them. Each bar is one group, and the length of the bar is how much "
              "of the market it is. The number beside each bar is the typical nightly price and "
              "the typical number of reviews. So you can read size and price at the same time.",
              "Start at the bottom. The red bar is a third of the whole market, at 177 dollars a "
              "night, with a median of zero reviews.",
              "The big bar above it is 41 per cent of the market at about 600 dollars. That is the "
              "normal middle of the market.",
              "Above that, a group of 12 per cent at 700 dollars, and these are the superhosts. "
              "They have 39 reviews at the median, so they are very active.",
              "And at the top, a small group of whole flats at more than 1,500 dollars a night.",
              "So the market is not one thing with one average. It is five different businesses, "
              "sitting side by side."],
         takeaway="Five different businesses, not one."),

    # ------------------------------------------------------------------ 9
    dict(n=9, part=3, kind="stats", seconds=80,
         title="The cheapest group is also the strangest",
         stats=[["33%", "of all listings"], ["HK$177", "per night"],
                ["96%", "owned by professional hosts"],
                ["0", "median number of reviews"]],
         cn="這是整份專案最有趣的一頁：便宜＋專業＋零評論＝掛牌但沒人住。",
         say=["But the most interesting group is the cheapest one.",
              "It is 33 per cent of the entire market. About 1,850 listings, at 177 dollars a "
              "night.",
              "Two more facts make it strange. First, 96 per cent of these listings belong to "
              "hosts with ten or more listings, so they are professionally managed. Second, the "
              "median number of reviews is zero. Not low — zero.",
              "So we have a third of the market that is cheap, professional, and has almost no "
              "guests.",
              "Why does this matter? Because when people quote how many short-term rental "
              "listings Hong Kong has, they count these too. Counting listings is not the same as "
              "counting activity.",
              "A simple reading of this group: an operator lists many cheap rooms, keeps the "
              "calendar open, and waits. The rooms are available, but nothing in the data suggests "
              "that many people are staying in them."],
         takeaway="A third of the market is listed but not active."),

    # ------------------------------------------------------------------ 10
    dict(n=10, part=3, kind="graph", seconds=40, image="fig08_segment_map.png",
         title="The groups sit in different parts of Hong Kong",
         points=["Each dot is one listing, coloured by group",
                 "Cheap rooms cluster in Wan Chai and Yau Tsim Mong"],
         graph=["Each dot is one listing, coloured by its group.",
                "The cheap rooms are packed into Wan Chai and Yau Tsim Mong, in the middle of the "
                "map.",
                "The expensive whole flats spread out to the Islands and Sai Kung, on the right "
                "and at the bottom."],
         cn="地圖只講一句：便宜的集中在灣仔／油尖旺，貴的散到離島／西貢。",
         say=["On the map, each dot is one listing, coloured by its group.",
              "You can see the cheap rooms are packed into Wan Chai and Yau Tsim Mong, in the "
              "middle of the map. The expensive whole flats spread out to the Islands and Sai "
              "Kung.",
              "So these groups are not just different prices. They are different businesses, in "
              "different places.",
              "[Name 4] will take question three."]),

    # ------------------------------------------------------------------ 11
    dict(n=11, part=4, kind="question", seconds=30,
         title="Question 3: what makes a listing expensive?",
         points=["'Expensive' means the top 25% of prices: HK$918 or more",
                 "That is about 1,400 listings"],
         cn="先定義「貴」＝最貴 25%（HK$918+），強調係相對而非絕對。",
         say=["Thank you. Question three.",
              "First we need a definition, because expensive only means something relative to "
              "something else.",
              "We call a listing expensive if it is in the top 25 per cent of prices. That is 918 "
              "dollars a night or more, which gives us about 1,400 listings.",
              "Then we trained models to predict that, from size, room type, district and "
              "amenities."]),

    # ------------------------------------------------------------------ 12
    dict(n=12, part=4, kind="graph", seconds=100, image="figB2_leakage.png",
         title="A mistake we made, and what it taught us",
         points=["Orange = the easy test. Blue = the honest test.",
                 "Every model looks worse when we test it honestly"],
         graph=["Four models, two bars each. Orange is the easy test, blue is the honest test.",
                "Read the orange bars: around 0.75, 0.74, 0.81, 0.81.",
                "Read the blue bars: every one is lower — 0.71, 0.71, 0.74, 0.75.",
                "The gap between the two bars is the information leak."],
         cn="這是全場最重要一頁。慢慢講：0.81 是假的，0.75 才是真的，差距 6 分。",
         say=["Before I show you the results, I want to show you a mistake we made. Because "
              "fixing it changed our conclusion.",
              "Our first test split the data randomly, and gave us a score of 0.81. That looked "
              "good.",
              "But then we looked at the data more carefully. 1,194 hosts own 5,603 listings. "
              "About five listings per host.",
              "So a random split puts the same host in the training data and in the test data. The "
              "model does not learn what makes a listing expensive. It memorises the host it has "
              "already seen, and copies that host's price.",
              "So we split the data by host instead. Now every test listing comes from a host the "
              "model has never seen, which is what happens in the real world.",
              "And the score dropped to 0.75.",
              "This chart shows the same four models, scored both ways. Orange is the easy test, "
              "blue is the honest test. Every single model looks worse.",
              "The gap is about six points. We report the lower number, and we report the gap."],
         takeaway="0.81 was flattering. 0.75 is honest."),

    # ------------------------------------------------------------------ 13
    dict(n=13, part=4, kind="stats", seconds=60,
         title="And the honest number holds on brand-new hosts",
         stats=[["86%", "accuracy"], ["0.75", "F1 across unseen hosts"],
                ["0.92", "ROC-AUC"], ["0.78", "F1 on a separate held-out set"]],
         cn="兩個獨立程序得出 0.75 和 0.78，互相印證——這句要講出來。",
         say=["So what is the final result?",
              "The best model reaches 86 per cent accuracy, and a score of 0.75 on hosts it has "
              "never seen.",
              "We also kept a completely separate group of hosts, about 20 per cent of them, and "
              "only tested on them at the very end. On those, it scores 0.78.",
              "So two estimates, from two different procedures, and they agree within three "
              "points. That is what we want when we say a number is reliable.",
              "One honest caveat: the model catches about three out of four expensive listings. "
              "It misses one in four. We chose not to tune that on the test data, because it "
              "would make the number look better than it is."]),

    # ------------------------------------------------------------------ 14
    dict(n=14, part=4, kind="graph", seconds=50, image="figB3_drivers.png",
         title="What actually drives the price",
         points=["Bars are ranked: longest bar = most important",
                 "Capacity is about three times the next feature"],
         graph=["The bars are ranked, with the most important at the top.",
                "The longest bar is how many guests the place can take. It is about three times "
                "the next one.",
                "Amenities are far down the list — the best amenity matters about ten times less "
                "than capacity."],
         cn="一句話總結：價錢係睇「幾大、咩類型」，唔係睇有冇健身室。",
         say=["Finally, what drives the price?",
              "This chart ranks the features by how much the model relies on them, most important "
              "at the top.",
              "At the top, far ahead of everything else: how many guests the place can take. It is "
              "about three times the next one.",
              "Then minimum nights, room type, and the host's number of listings. Amenities are "
              "much further down. The best amenity matters about ten times less than capacity.",
              "In plain words: price is about how big the place is and what kind of unit it is. It "
              "is not about whether there is a gym.",
              "[Name 5] will take the last question."]),

    # ------------------------------------------------------------------ 15
    dict(n=15, part=5, kind="question", seconds=30,
         title="Question 4: do certain combinations mean expensive?",
         points=["Same idea as 'people who buy bread also buy butter'",
                 "Here, each listing is a basket of features"],
         cn="用超市購物籃比喻關聯規則，一聽就明。",
         say=["Thank you. The last question.",
              "Instead of predicting one listing at a time, we asked a different question: do "
              "certain combinations of features go together?",
              "This is association rule mining. It is the same technique supermarkets use, to "
              "discover that people who buy bread also buy butter. Here, each listing is a basket "
              "of features."]),

    # ------------------------------------------------------------------ 16
    dict(n=16, part=5, kind="graph", seconds=110, image="figB4_rules.png",
         title="Expensive and cheap listings each have a signature",
         points=["Each bar is one rule; longer bar = stronger rule",
                 "Blue = leads to expensive. Red = leads to cheap"],
         graph=["Each bar is one rule, and the longer the bar, the stronger the rule.",
                "The blue bars are the top two; read them first. The red bars at the bottom are "
                "the cheap rules.",
                "A whole flat, for five or more guests, with an elevator: expensive 91 times out "
                "of 100."],
         cn="先講藍色（91%），再講紅色（84%），最後點出紅色同分群結果一致。",
         say=["Each bar is one rule, and the longer the bar, the stronger the rule. All of these "
              "are strong, so I will read the two ends.",
              "Start with the top blue bar. A whole flat, for five or more guests, with an "
              "elevator. That combination is an expensive listing 91 times out of 100.",
              "Remember that only about 25 per cent of listings are expensive. So 91 per cent is "
              "not a small difference. That is what the lift number means: 3.7 times better than "
              "guessing.",
              "The second blue bar is almost the same story: five or more guests, long stays "
              "allowed, whole flat. 89 per cent.",
              "Now the red bars at the bottom. A private room on Hong Kong Island with no reviews "
              "is a cheap listing 84 times out of 100. A private room with a kitchen and no "
              "reviews is cheap 83 times out of 100.",
              "And here is why this slide matters to us. That red rule is the same dormant group "
              "we found with clustering, and the same story the classifier told us. Three "
              "completely different methods, and they agree.",
              "That agreement is the strongest evidence we have."],
         takeaway="Three methods, one story."),

    # ------------------------------------------------------------------ 17
    dict(n=17, part=5, kind="points", seconds=50,
         title="What this means",
         points=["Regulating occasional hosts would miss most of the volume",
                 "A third of listings are listed but not really active",
                 "So listing counts overstate the real short-term supply"],
         cn="把發現翻譯成政策含意，三句就夠，不要展開。",
         say=["So what does it all mean?",
              "For policy: if you wanted to regulate short-term rentals, going after occasional "
              "hosts would miss most of the volume. Two thirds of it is professional.",
              "And because a third of listings are listed but not really active, listing counts "
              "overstate the real short-term supply. That is the practical value of doing the "
              "analysis instead of just counting.",
              "If you are regulating this market, the unit to target is the operator, not the "
              "listing, and not the household.",
              "That is question four, and that is the end of my part."],
         takeaway="Count activity, not listings."),

    # ------------------------------------------------------------------ 18
    dict(n=18, part=1, kind="points", seconds=50,
         title="What this study cannot tell you",
         points=["One snapshot, so no trends",
                 "Asking prices, not what guests actually paid",
                 "Occupancy is a proxy: hosts can block days by hand",
                 "One platform only",
                 "We show co-location, not causation"],
         cn="限制要講得體，不要道歉；講「我們知道自己做不到什麼」反而是加分。",
         say=["Of course, this study has limits, and I want to be clear about them.",
              "It is one snapshot, so we cannot see trends over time. We cannot say whether "
              "professional supply is growing.",
              "The prices are asking prices, not what guests actually paid.",
              "Our measure of occupancy is a proxy, because hosts can block days in the calendar "
              "by hand. So we use it to describe segments, never as something to predict.",
              "We only see one platform.",
              "And we do not claim that Airbnb causes higher rents. We only show that the two are "
              "concentrated in the same places."]),

    # ------------------------------------------------------------------ 19
    dict(n=19, part=1, kind="takeaways", seconds=50,
         title="Three things to take away",
         points=["63% of listings belong to hosts with ten or more listings",
                 "A third of the market is cheap, professional, and dormant",
                 "Price is predictable from size and unit type — and our evaluation is honest"],
         cn="結尾只講這三句，講完就停，不要加新內容。",
         say=["To close, three things.",
              "One. Hong Kong's short-term rental market is a professional industry. 63 per cent "
              "of listings belong to hosts with ten or more, and one single account has 344.",
              "Two. A third of it is dormant. Cheap rooms, professionally owned, and never "
              "reviewed. So listing counts are not activity.",
              "Three. Price is predictable from size and unit type, not from amenities. And we can "
              "show the evaluation is honest when the host is new.",
              "Those three sentences are the whole project."]),

    # ------------------------------------------------------------------ 20
    dict(n=20, part=1, kind="thanks", seconds=20,
         title="Thank you — questions welcome",
         subtitle="Project code, report and agent logs are in our GitHub repository",
         cn="講完就停，把畫面留在這頁，等問題。",
         say=["That is our project. Thank you for listening.",
              "The code, the report and our agent logs are all in the GitHub repository.",
              "We are happy to take your questions."]),
]


# ------------------------------------------------------------------ helpers
def words(slide) -> int:
    """Number of spoken words on a slide."""
    return sum(len(line.split()) for line in slide["say"])


def cumulative_start(index: int) -> int:
    """Seconds elapsed before slide at position `index` (0-based)."""
    return sum(s["seconds"] for s in SLIDES[:index])


def clock(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


TOTAL_WORDS = sum(words(s) for s in SLIDES)
