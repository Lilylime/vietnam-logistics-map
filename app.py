from flask import Flask
import folium
import json
from shapely.geometry import shape
from folium.plugins import BeautifyIcon
import os

app = Flask(__name__)

@app.route("/")
def vietnam_map():

    # load geojson
    geo_path = os.path.join(os.path.dirname(__file__), "gadm41_VNM_1.json")

    with open(geo_path, encoding="utf-8") as f:
        geo = json.load(f)

    # giới hạn bản đồ Việt Nam
    bounds = [[8,102],[24,110]]

    m = folium.Map(
        location=[16,108],
        zoom_start=6,
        tiles="cartodbpositron",
        min_zoom=5,
        max_zoom=8,
        max_bounds=True
    )

    m.fit_bounds(bounds)

    # tỉnh logistics
    purple_list = [
        "HưngYên","HàNội","BắcNinh","BắcGiang","HảiDương","HảiPhòng",
        "VĩnhPhúc","HàNam","NamĐịnh","ĐàNẵng","QuảngNam","QuảngNgãi",
        "BìnhPhước","LongAn","TâyNinh","ĐồngNai","BìnhDương","HồChíMinh"
    ]

    # dữ liệu tuyến kho
    popup_data = {
        "HưngYên": [
            "Kho Long An → Hưng Yên: 1650 km"
        ],
        "HàNội": [
            "Kho Hưng Yên → Hà Nội : 60 km",
            "Kho Long An → Hà Nội : 1650 km"
        ],
        "BắcNinh": [
            "Kho Hưng Yên → Bắc Ninh : 77 km",
            "Kho Long An → Bắc Ninh : 1670 km"
        ],
        "BắcGiang": [
            "Kho Hưng Yên → Bắc Giang : 85 km",
            "Kho Long An → Bắc Giang : 1700 km"
        ],
        "HảiDương": [
            "Kho Hưng Yên → Hải Dương : 50 km",
            "Kho Long An → Hải Dương : 1680 km"
        ],
        "HảiPhòng": [
            "Kho Hưng Yên → Hải Phòng : 95 km",
            "Kho Long An → Hải Phòng : 1720 km"
        ],
        "VĩnhPhúc": [
            "Kho Hưng Yên → Vĩnh Phúc : 95 km",
            "Kho Long An → Vĩnh Phúc : 1690 km"
        ],
        "HàNam": [
            "Kho Hưng Yên → Hà Nam : 45 km",
            "Kho Long An → Hà Nam : 1600 km"
        ],
        "NamĐịnh": [
            "Kho Hưng Yên → Nam Định : 60 km",
            "Kho Long An → Nam Định : 1650 km"
        ],
        "ĐàNẵng": [
            "Kho Hưng Yên → Đà Nẵng : 820 km",
            "Kho Long An → Đà Nẵng : 930 km"
        ],
        "QuảngNam": [
            "Kho Hưng Yên → Quảng Nam : 860 km",
            "Kho Long An → Quảng Nam : 960 km"
        ],
        "QuảngNgãi": [
            "Kho Hưng Yên → Quảng Ngãi : 920 km",
            "Kho Long An → Quảng Ngãi : 1020 km"
        ],
        "BìnhPhước": [
            "Kho Hưng Yên → Bình Phước : 1720 km",
            "Kho Long An → Bình Phước : 160 km"
        ],
        "LongAn": [
            "Kho Hưng Yên → Long An : 1650 km"
        ],
        "TâyNinh": [
            "Kho Hưng Yên → Tây Ninh: 1720 km",
            "Kho Long An → Tây Ninh : 110 km"
        ],
        "ĐồngNai": [
            "Kho Hưng Yên → Đồng Nai: 1660 km",
            "Kho Long An → Đồng Nai : 70 km"
        ],
        "HồChíMinh": [
            "Kho Hưng Yên → Hồ Chí Minh: 1630 km",
            "Kho Long An → Hồ Chí Minh : 40 km"
        ]
    }

    # style tỉnh
    def style_function(feature):

        province = feature["properties"]["NAME_1"]

        if province in purple_list:
            return {
                "fillColor": "#800080",
                "color": "white",
                "weight": 1,
                "fillOpacity": 0.9
            }

        return {
            "fillColor": "#A7A7A2",
            "color": "white",
            "weight": 1,
            "fillOpacity": 0.9
        }

    folium.GeoJson(
        geo,
        style_function=style_function
    ).add_to(m)

    # loop từng tỉnh
    for feature in geo["features"]:

        province = feature["properties"]["NAME_1"]

        if province in purple_list:

            geom = shape(feature["geometry"])
            centroid = geom.centroid

            routes = popup_data.get(province, ["Thông tin tuyến đang cập nhật"])

            bullet_text = "<br>• " + "<br>• ".join(routes)

            html_popup = f"""
            <div style="
                width:240px;
                font-size:14px;
                line-height:1.5;
            ">
                <b>{province}</b><br>
                {bullet_text}
            </div>
            """

            popup = folium.Popup(html_popup, max_width=260)

            # Hà Nội + HCM
            if province in ["HàNội","HồChíMinh"]:

                folium.Marker(
                    [centroid.y, centroid.x],
                    tooltip=province,
                    popup=popup,
                    icon=folium.Icon(
                        color="red",
                        icon="star",
                        prefix="fa"
                    )
                ).add_to(m)

            # tỉnh khác
            else:

                folium.Marker(
                    [centroid.y, centroid.x],
                    tooltip=province,
                    popup=popup,
                    icon=BeautifyIcon(
                        icon="truck",
                        icon_shape="marker",
                        border_width=0,
                        background_color="transparent",
                        text_color="orange"
                    )
                ).add_to(m)

            # label tên tỉnh
            folium.Marker(
                [centroid.y, centroid.x],
                icon=folium.DivIcon(
                    html=f"""
                    <div style="
                        font-size:16px;
                        font-weight:bold;
                        color:black;
                        text-shadow:1px 1px 3px white;
                        pointer-events:none;
                    ">
                    {province}
                    </div>
                    """
                )
            ).add_to(m)

    return m._repr_html_()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)