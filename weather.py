import streamlit as st
import requests
from datetime import datetime, timedelta
import random

# 页面配置
st.set_page_config(page_title="天气助手", page_icon="🌤️")

# 中国地级城市列表（含4个直辖市）
CHINA_CITIES = [
    # 直辖市
    "北京", "上海", "天津", "重庆",
    # 河北省
    "石家庄", "唐山", "秦皇岛", "邯郸", "邢台", "保定", "张家口", "承德", "沧州", "廊坊", "衡水",
    # 山西省
    "太原", "大同", "阳泉", "长治", "晋城", "朔州", "晋中", "运城", "忻州", "临汾", "吕梁",
    # 内蒙古自治区
    "呼和浩特", "包头", "乌海", "赤峰", "通辽", "鄂尔多斯", "呼伦贝尔", "巴彦淖尔", "乌兰察布", "兴安盟", "锡林郭勒盟", "阿拉善盟",
    # 辽宁省
    "沈阳", "大连", "鞍山", "抚顺", "本溪", "丹东", "锦州", "营口", "阜新", "辽阳", "盘锦", "铁岭", "朝阳", "葫芦岛",
    # 吉林省
    "长春", "吉林", "四平", "辽源", "通化", "白山", "松原", "白城", "延边朝鲜族自治州",
    # 黑龙江省
    "哈尔滨", "齐齐哈尔", "鸡西", "鹤岗", "双鸭山", "大庆", "伊春", "佳木斯", "七台河", "牡丹江", "黑河", "绥化", "大兴安岭地区",
    # 江苏省
    "南京", "无锡", "徐州", "常州", "苏州", "南通", "连云港", "淮安", "盐城", "扬州", "镇江", "泰州", "宿迁",
    # 浙江省
    "杭州", "宁波", "温州", "嘉兴", "湖州", "绍兴", "金华", "衢州", "舟山", "台州", "丽水",
    # 安徽省
    "合肥", "芜湖", "蚌埠", "淮南", "马鞍山", "淮北", "铜陵", "安庆", "黄山", "滁州", "阜阳", "宿州", "六安", "亳州", "池州", "宣城",
    # 福建省
    "福州", "厦门", "莆田", "三明", "泉州", "漳州", "南平", "龙岩", "宁德",
    # 江西省
    "南昌", "景德镇", "萍乡", "九江", "新余", "鹰潭", "赣州", "吉安", "宜春", "抚州", "上饶",
    # 山东省
    "济南", "青岛", "淄博", "枣庄", "东营", "烟台", "潍坊", "济宁", "泰安", "威海", "日照", "临沂", "德州", "聊城", "滨州", "菏泽",
    # 河南省
    "郑州", "开封", "洛阳", "平顶山", "安阳", "鹤壁", "新乡", "焦作", "濮阳", "许昌", "漯河", "三门峡", "南阳", "商丘", "信阳", "周口", "驻马店", "济源",
    # 湖北省
    "武汉", "黄石", "十堰", "宜昌", "襄阳", "鄂州", "荆门", "孝感", "荆州", "黄冈", "咸宁", "随州", "恩施土家族苗族自治州", "仙桃", "潜江", "天门", "神农架林区",
    # 湖南省
    "长沙", "株洲", "湘潭", "衡阳", "邵阳", "岳阳", "常德", "张家界", "益阳", "郴州", "永州", "怀化", "娄底", "湘西土家族苗族自治州",
    # 广东省
    "广州", "韶关", "深圳", "珠海", "汕头", "佛山", "江门", "湛江", "茂名", "肇庆", "惠州", "梅州", "汕尾", "河源", "阳江", "清远", "东莞", "中山", "潮州", "揭阳", "云浮",
    # 广西壮族自治区
    "南宁", "柳州", "桂林", "梧州", "北海", "防城港", "钦州", "贵港", "玉林", "百色", "贺州", "河池", "来宾", "崇左",
    # 海南省
    "海口", "三亚", "三沙", "儋州", "五指山", "琼海", "文昌", "万宁", "东方",
    # 四川省
    "成都", "自贡", "攀枝花", "泸州", "德阳", "绵阳", "广元", "遂宁", "内江", "乐山", "南充", "眉山", "宜宾", "广安", "达州", "雅安", "巴中", "资阳",
    # 贵州省
    "贵阳", "六盘水", "遵义", "安顺", "毕节", "铜仁",
    # 云南省
    "昆明", "曲靖", "玉溪", "保山", "昭通", "丽江", "普洱", "临沧",
    # 西藏自治区
    "拉萨", "日喀则", "昌都", "林芝", "山南", "那曲", "阿里地区",
    # 陕西省
    "西安", "铜川", "宝鸡", "咸阳", "渭南", "延安", "汉中", "榆林", "安康", "商洛",
    # 甘肃省
    "兰州", "嘉峪关", "金昌", "白银", "天水", "武威", "张掖", "平凉", "酒泉", "庆阳", "定西", "陇南",
    # 青海省
    "西宁", "海东",
    # 宁夏回族自治区
    "银川", "石嘴山", "吴忠", "固原", "中卫",
    # 新疆维吾尔自治区
    "乌鲁木齐", "克拉玛依", "吐鲁番", "哈密",
]

# OpenWeatherMap 英文转中文映射
weather_translation = {
    "clear sky": "晴",
    "few clouds": "多云",
    "scattered clouds": "多云",
    "broken clouds": "多云",
    "overcast clouds": "阴",
    "mist": "雾",
    "smoke": "雾霾",
    "haze": "霾",
    "sand, dust whirls": "沙尘",
    "fog": "雾",
    "sand": "沙尘",
    "dust": "沙尘",
    "volcanic ash": "火山灰",
    "squalls": "狂风",
    "tornado": "龙卷风",
    "light rain": "小雨",
    "moderate rain": "中雨",
    "heavy intensity rain": "大雨",
    "very heavy rain": "暴雨",
    "extreme rain": "特大暴雨",
    "freezing rain": "冻雨",
    "light intensity shower rain": "小雨",
    "shower rain": "阵雨",
    "heavy intensity shower rain": "大雨",
    "ragged shower rain": "阵雨",
    "light snow": "小雪",
    "snow": "雪",
    "heavy snow": "大雪",
    "sleet": "雨夹雪",
    "light shower sleet": "雨夹雪",
    "shower sleet": "雨夹雪",
    "light rain and snow": "雨夹雪",
    "rain and snow": "雨夹雪",
    "light shower snow": "小雪",
    "shower snow": "阵雪",
    "heavy shower snow": "大雪",
    "thunderstorm": "雷阵雨",
    "thunderstorm with light rain": "雷阵雨",
    "thunderstorm with rain": "雷阵雨",
    "thunderstorm with heavy rain": "雷阵雨",
    "light thunderstorm": "雷阵雨",
    "heavy thunderstorm": "强雷阵雨",
    "ragged thunderstorm": "雷阵雨",
    "thunderstorm with light drizzle": "雷阵雨",
    "thunderstorm with drizzle": "雷阵雨",
    "thunderstorm with heavy drizzle": "雷阵雨"
}

# 天气图标映射（中文）
weather_icons = {
    "晴": "☀️",
    "多云": "⛅",
    "阴": "☁️",
    "小雨": "🌧️",
    "中雨": "🌧️",
    "大雨": "⛈️",
    "暴雨": "⛈️",
    "雷阵雨": "⛈️",
    "雪": "❄️",
    "雾": "🌫️",
    "阵雨": "🌧️",
    "雨夹雪": "🌧️"
}


def get_city_coord(city_name):
    """获取城市的经纬度坐标"""
    # 使用 OpenWeatherMap Geocoding API
    api_key = st.secrets.get("OPENWEATHERMAP_API_KEY", "")
    if not api_key:
        return None, None

    url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={api_key}"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                return data[0]["lat"], data[0]["lon"], data[0]["name"]
        return None, None, None
    except Exception as e:
        st.error(f"查询城市坐标失败: {e}")
        return None, None, None


def get_real_weather(city_name):
    """使用 OpenWeatherMap API 获取天气数据（免费版只支持5天预报）"""
    # 获取城市坐标
    lat, lon, found_city = get_city_coord(city_name)

    if not lat or not lon:
        return None

    api_key = st.secrets.get("OPENWEATHERMAP_API_KEY", "")
    if not api_key:
        return None

    # OpenWeatherMap 免费版只支持5天预报（每3小时一个数据点）
    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"

    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            city = data["city"]["name"]

            # 第一个数据点作为当前天气
            current_data = data["list"][0]
            condition_en = current_data["weather"][0]["description"]
            condition_cn = weather_translation.get(condition_en, condition_en)

            weather_data = {
                "city": found_city if found_city else city,
                "current": {
                    "temperature": round(current_data["main"]["temp"], 1),
                    "condition": condition_cn,
                    "humidity": current_data["main"]["humidity"],
                    "wind_speed": round(current_data["wind"]["speed"], 1),
                    "wind_dir": current_data["wind"].get("deg", 0),
                    "feels_like": round(current_data["main"]["feels_like"], 1),
                    "uv_index": "未知",
                    "visibility": round(current_data.get("visibility", 10000) / 1000, 1),
                    "pressure": current_data["main"]["pressure"]
                },
                "forecast": []
            }

            # 处理未来5天预报（OpenWeatherMap 免费版限制）
            daily_forecasts = {}
            for item in data["list"]:
                dt = datetime.fromtimestamp(item["dt"])
                day_key = dt.strftime("%Y-%m-%d")

                # 如果还没有这个日期的数据，或者当前时间更接近12点，就更新
                if day_key not in daily_forecasts:
                    daily_forecasts[day_key] = item
                else:
                    # 选择最接近12点的数据
                    current_hour = abs(dt.hour - 12)
                    existing_hour = abs(datetime.fromtimestamp(daily_forecasts[day_key]["dt"]).hour - 12)
                    if current_hour < existing_hour:
                        daily_forecasts[day_key] = item

            # 将每天的预报数据整理成我们需要的格式（跳过今天）
            for day_str in sorted(daily_forecasts.keys())[1:6]:  # 取未来5天
                day_data = daily_forecasts[day_str]
                day_dt = datetime.fromtimestamp(day_data["dt"])
                condition_en = day_data["weather"][0]["description"]
                condition_cn = weather_translation.get(condition_en, condition_en)

                # 从当天多个数据点中找到最高温和最低温
                day_all_data = [item for item in data["list"]
                              if datetime.fromtimestamp(item["dt"]).strftime("%Y-%m-%d") == day_str]
                if day_all_data:
                    temps = [d["main"]["temp_max"] if "temp_max" in d["main"] else d["main"]["temp"]
                           for d in day_all_data]
                    high_temp = round(max(temps), 1)
                    low_temp = round(min(temps), 1)
                else:
                    high_temp = round(day_data["main"]["temp_max"], 1)
                    low_temp = round(day_data["main"]["temp_min"], 1)

                weather_data["forecast"].append({
                    "date": day_dt.strftime("%m-%d"),
                    "high": high_temp,
                    "low": low_temp,
                    "condition": condition_cn
                })

            return weather_data
        else:
            st.error(f"API 返回错误 (HTTP {response.status_code}): {response.text}")
            return None
    except Exception as e:
        st.error(f"获取天气失败: {e}")
        return None


def display_weather(weather_data, forecast_days=5):
    """美化显示天气信息"""
    current = weather_data["current"]
    icon = weather_icons.get(current["condition"], "🌤️")

    # 当前天气卡片
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 30px; border-radius: 20px; color: white; text-align: center;'>
        <h1 style='font-size: 60px; margin: 0;'>{current['temperature']}°C</h1>
        <p style='font-size: 24px; margin: 10px 0;'>{icon} {current['condition']}</p>
        <p style='font-size: 18px; margin: 0;'>📍 {weather_data['city']}</p>
    </div>
    """, unsafe_allow_html=True)

    # 详细信息
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("体感温度", f"{current['feels_like']}°C")
    with col2:
        st.metric("湿度", f"{current['humidity']}%")
    with col3:
        # 将风向角度转为方位
        wind_dir = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        dir_text = wind_dir[int((current['wind_dir'] % 360) / 22.5)]
        st.metric(f"{dir_text} 风速", f"{current['wind_speed']} m/s")
    with col4:
        st.metric("气压", f"{current['pressure']} hPa")

    col5, col6 = st.columns(2)
    with col5:
        st.metric("能见度", f"{current['visibility']} km")
    with col6:
        st.metric("紫外线指数", current['uv_index'])

    st.markdown("---")

    # 预报标题显示天数限制说明
    st.subheader(f"📅 未来{forecast_days}天天气预报")
    if forecast_days < 14:
        st.caption("⚠️ OpenWeatherMap 免费版仅支持5天预报，14天预报需要付费版")

    # 未来预报
    # 分两行显示
    cols_per_row = 7 if forecast_days == 14 else 5

    for row in range(0, len(weather_data["forecast"]), cols_per_row):
        forecast_cols = st.columns(cols_per_row)
        for i in range(cols_per_row):
            if row + i < len(weather_data["forecast"]):
                day = weather_data["forecast"][row + i]
                with forecast_cols[i]:
                    day_icon = weather_icons.get(day["condition"], "🌤️")
                    padding = "15px 10px" if forecast_days == 14 else "20px 15px"
                    st.markdown(f"""
                    <div style='background: #f0f2f6; padding: {padding}; border-radius: 15px; text-align: center; min-height: 140px;'>
                        <p style='font-size: 16px; margin: 5px 0;'><b>{day['date']}</b></p>
                        <p style='font-size: 32px; margin: 8px 0;'>{day_icon}</p>
                        <p style='font-size: 14px; margin: 5px 0;'>{day['high']}° / {day['low']}°</p>
                        <p style='font-size: 12px; margin: 0;'>{day['condition']}</p>
                    </div>
                    """, unsafe_allow_html=True)

    # 穿衣建议
    st.markdown("---")
    st.subheader("💡 穿衣建议")

    temp = current["temperature"]
    condition = current["condition"]

    if "雨" in condition or "雪" in condition:
        suggestion = "今天有" + condition + "，记得带伞和穿防水外套"
    elif temp < 5:
        suggestion = "天气寒冷，建议穿羽绒服、棉衣等厚外套，注意保暖"
    elif temp < 15:
        suggestion = "天气较冷，建议穿毛衣、夹克、羽绒服等"
    elif temp < 22:
        suggestion = "天气凉爽，建议穿长袖、薄外套"
    elif temp < 28:
        suggestion = "天气舒适，建议穿短袖、T恤、长裤"
    else:
        suggestion = "天气炎热，建议穿短袖、裙子，注意防晒和补水"

    st.info(suggestion)


# 主界面
st.title("🌤️ 全国天气查询")

# 城市选择
col1, col2, col3 = st.columns([2, 1, 1])

with col1:
    selected_city = st.selectbox("选择城市", CHINA_CITIES, index=1)  # 默认选中上海

with col2:
    refresh = st.button("刷新天气")

# 获取 OpenWeatherMap API Key
api_key = st.secrets.get("OPENWEATHERMAP_API_KEY", "")

# 如果没有配置 API Key，显示提示
if not api_key:
    st.warning("""
    ⚠️ **未配置 OpenWeatherMap API Key**

    请在 `.streamlit/secrets.toml` 文件中添加：
    ```
    OPENWEATHERMAP_API_KEY = "你的API Key"
    ```
    """)
    st.stop()

# 获取天气数据
weather_data = get_real_weather(selected_city)

if weather_data:
    # OpenWeatherMap 免费版只支持5天预报
    display_weather(weather_data, forecast_days=5)
else:
    st.warning("获取天气数据失败，请检查网络连接和 API Key 配置")

# 页脚
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray; font-size: 12px;'>"
    "数据来源: OpenWeatherMap API (免费版仅支持5天预报) | "
    "更新时间: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") +
    "</div>",
    unsafe_allow_html=True
)
