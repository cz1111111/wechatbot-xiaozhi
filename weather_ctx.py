def weather_context(text, json, urllib_request):
    cities = ["北京", "上海", "广州", "深圳", "杭州", "成都", "重庆", "天津", "南京", "武汉", "西安", "苏州", "长沙", "郑州", "青岛", "大连", "厦门", "昆明", "哈尔滨", "沈阳", "济南", "合肥", "福州", "宁波", "无锡", "东莞", "佛山", "石家庄", "太原", "南昌", "贵阳", "南宁", "兰州", "海口", "长春", "呼和浩特", "乌鲁木齐", "拉萨", "银川", "西宁"]
    names = {"北京": "Beijing", "上海": "Shanghai", "广州": "Guangzhou", "深圳": "Shenzhen", "杭州": "Hangzhou", "成都": "Chengdu", "重庆": "Chongqing", "天津": "Tianjin", "南京": "Nanjing", "武汉": "Wuhan", "西安": "Xian", "苏州": "Suzhou", "长沙": "Changsha", "郑州": "Zhengzhou", "青岛": "Qingdao", "大连": "Dalian", "厦门": "Xiamen", "昆明": "Kunming", "哈尔滨": "Harbin", "沈阳": "Shenyang", "济南": "Jinan", "合肥": "Hefei", "福州": "Fuzhou", "宁波": "Ningbo", "无锡": "Wuxi", "东莞": "Dongguan", "佛山": "Foshan", "石家庄": "Shijiazhuang", "太原": "Taiyuan", "南昌": "Nanchang", "贵阳": "Guiyang", "南宁": "Nanning", "兰州": "Lanzhou", "海口": "Haikou", "长春": "Changchun", "呼和浩特": "Hohhot", "乌鲁木齐": "Urumqi", "拉萨": "Lhasa", "银川": "Yinchuan", "西宁": "Xining"}
    city = next((c for c in cities if c in text), None)
    if not city:
        import re
        m = re.search(r"([一-龥]{2,6}?)(?:今天|明天|后天|现在|的)?天气", text)
        if m:
            cand = re.sub(r"^(请|麻烦|帮我|查一下|查询|查|看看|看|告诉我|我想知道|问一下|今天|明天|现在|的)+", "", m.group(1))
            if 2 <= len(cand) <= 6 and cand not in ("今天", "明天", "现在", "这里", "那里", "本地"):
                city = cand
    city = city or "北京"
    try:
        import urllib.parse
        url = "https://wttr.in/" + urllib.parse.quote(names.get(city, city)) + "?format=j1"
        req = urllib_request.Request(url, headers={"User-Agent": "curl/8.0"})
        with urllib_request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)
        cur = data["current_condition"][0]
        today = data["weather"][0]
        desc = cur["weatherDesc"][0]["value"]
        return "以下是刚从 wttr.in 查询到的" + city + "天气，请据此回答用户，不要说无法获取实时天气：当前天气 " + desc + "，气温 " + cur["temp_C"] + "°C，体感 " + cur["FeelsLikeC"] + "°C，湿度 " + cur["humidity"] + "%，风速 " + cur["windspeedKmph"] + " km/h；今日最高 " + today["maxtempC"] + "°C，最低 " + today["mintempC"] + "°C。"
    except Exception:
        return ""
