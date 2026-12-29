# 石の図鑑の写真（1種類 = 1枚）。build.py がページの冒頭に出し、撮影者とライセンスを写真の下に書く。
# 写真はウィキメディア・コモンズから、自由に使えるもの（CC0・パブリックドメイン）か、
# 撮影者名とライセンスを書けば使えるもの（CC BY・CC BY-SA）だけを選ぶ。営利禁止（NC）・改変禁止（ND）は使わない。
# 縮小して /images/stones/<id>.webp に置く（中身は切り取らない）。
# 項目：page（コモンズのファイルのページ）・author・license・license_url・w・h（置いた画像の大きさ）・alt（任意）

# 2026年11月18日、運営者の依頼で30種類分を選んだ（縮小のみ。コモンズの各ページで撮影者・ライセンスを確認できる）
PHOTOS = {
    "granite": dict(page="https://commons.wikimedia.org/wiki/File:Granite_26_(49199871943).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=691),
    "andesite": dict(page="https://commons.wikimedia.org/wiki/File:Hornblende_andesite_(GeoDIL_number_-_91).jpg",
               author="Twyla Baker", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=860, h=651),
    "basalt": dict(page="https://commons.wikimedia.org/wiki/File:Rock_sample_4_Aphanitic_basalt_Addi_Amyuq_pass.jpg",
               author="Jan Nyssen", license="CC BY-SA 4.0", license_url="https://creativecommons.org/licenses/by-sa/4.0", w=988, h=1000),
    "rhyolite": dict(page="https://commons.wikimedia.org/wiki/File:Rhyolite_(GeoDIL_number_-_52).jpg",
               author="Joseph H. Hartman", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1000, h=663),
    "obsidian": dict(page="https://commons.wikimedia.org/wiki/File:Obsidian_8.jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=751),
    "pumice": dict(page="https://commons.wikimedia.org/wiki/File:Dacitic_pumice_(Holocene,_Mt._St_Helens).jpg",
               author="ScoriaPumice", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1000, h=649),
    "diorite": dict(page="https://commons.wikimedia.org/wiki/File:Diorite_(Salem_Gabbro-Diorite,_Middle_Ordovician,_460_Ma;_Salem,_Essex_County,_Massachusetts,_USA)_1.jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=860, h=805),
    "gabbro": dict(page="https://commons.wikimedia.org/wiki/File:Gabbro_(GeoDIL_number_-_94).jpg",
               author="Darla Sondrol", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=860, h=666),
    "peridotite": dict(page="https://commons.wikimedia.org/wiki/File:Peridotite_(GeoDIL_number_-_465).jpg",
               author="Nessa Eull", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=860, h=570),
    "tuff": dict(page="https://commons.wikimedia.org/wiki/File:Volcanic_tuff_(near_Cripple_Creek,_Colorado,_USA)_1.jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=801),
    "sandstone": dict(page="https://commons.wikimedia.org/wiki/File:Berea_Sandstone_(GeoDIL_number_-_236).jpg",
               author="Darla Sondrol", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1000, h=663),
    "mudstone": dict(page="https://commons.wikimedia.org/wiki/File:Mudstone_(Graneros_Formation,_Upper_Cretaceous;_Ponca_State_Park,_Nebraska,_USA).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=659),
    "conglomerate": dict(page="https://commons.wikimedia.org/wiki/File:Conglomerate_core_section.jpg",
               author="Jstuby at en.wikipedia", license="パブリックドメイン", license_url="", w=992, h=1000),
    "limestone": dict(page="https://commons.wikimedia.org/wiki/File:Limestone,_Nagyhars%C3%A1ny.jpg",
               author="Szilas", license="パブリックドメイン", license_url="", w=1000, h=841),
    "chert": dict(page="https://commons.wikimedia.org/wiki/File:Ferruginous_chert_(%22jasper%22)_(19980377486).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=773),
    "slate": dict(page="https://commons.wikimedia.org/wiki/File:Gray_slate_(GeoDIL_number_-_15).jpg",
               author="Dexter Perkins", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=960, h=736),
    "schist": dict(page="https://commons.wikimedia.org/wiki/File:Schist_detail.jpg",
               author="Michael C. Rygel", license="CC BY-SA 3.0", license_url="https://creativecommons.org/licenses/by-sa/3.0", w=1000, h=750),
    "serpentinite": dict(page="https://commons.wikimedia.org/wiki/File:Magnetitic_serpentinite_(Red_Lodge_Chromite_District,_Precambrian;_Rock_Creek_Canyon,_Beartooth_Mountains,_Montana,_USA)_4.jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=627, h=1000),
    "marble": dict(page="https://commons.wikimedia.org/wiki/File:White_marble_(GeoDIL_number_-_507).jpg",
               author="Nessa Eull", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1000, h=755),
    "hornfels": dict(page="https://commons.wikimedia.org/wiki/File:Hornfels_(GeoDIL_number_-_502).jpg",
               author="Nessa Eull", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=860, h=649),
    "gneiss": dict(page="https://commons.wikimedia.org/wiki/File:Gneiss_2_(33239757534).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=747),
    "quartz": dict(page="https://commons.wikimedia.org/wiki/File:Quartz,_Tibet.jpg",
               author="JJ Harrison", license="CC BY-SA 2.5", license_url="https://creativecommons.org/licenses/by-sa/2.5", w=998, h=1000),
    "feldspar": dict(page="https://commons.wikimedia.org/wiki/File:OrthoclaseBresil.jpg",
               author="Didier Descouens", license="CC BY-SA 4.0", license_url="https://creativecommons.org/licenses/by-sa/4.0", w=1000, h=666),
    "mica": dict(page="https://commons.wikimedia.org/wiki/File:Biotite_mica_3_(31304651483).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=841),
    "agate": dict(page="https://commons.wikimedia.org/wiki/File:Agate_de_l%27Esterel.jpg",
               author="Vassil", license="パブリックドメイン", license_url="", w=1000, h=837),
    "jade": dict(page="https://commons.wikimedia.org/wiki/File:%E7%B3%B8%E9%AD%9A%E5%B7%9D%E5%B8%82%E7%94%A2%E5%90%84%E5%BC%8F%E7%BF%A1%E7%BF%A0.jpg",
               author="丘崈", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1000, h=750),
    "magnetite": dict(page="https://commons.wikimedia.org/wiki/File:Magnetite-49193.jpg",
               author="Robert M. Lavinsky", license="CC BY-SA 3.0", license_url="https://creativecommons.org/licenses/by-sa/3.0", w=500, h=346),
    "calcite": dict(page="https://commons.wikimedia.org/wiki/File:020220313_104404_Iceland_spar.jpg",
               author="Silar", license="CC BY-SA 4.0", license_url="https://creativecommons.org/licenses/by-sa/4.0", w=791, h=1000),
    "pyrite": dict(page="https://commons.wikimedia.org/wiki/File:Cubic_crystal_of_pyrite_in_metamarlstone_(Navajun,_Spain)_1_(18942531190).jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=800),
    "garnet": dict(page="https://commons.wikimedia.org/wiki/File:Almandine_garnet_1.jpg",
               author="James St. John", license="CC BY 2.0", license_url="https://creativecommons.org/licenses/by/2.0", w=1000, h=923),
}

# 読みもの（stones.py の trivia）の文章のすぐ下に出す、場所や景色の写真。1枚目が大きく、残りは2列で並ぶ。
# 選び方・ライセンスの決まりは上の PHOTOS と同じ。横1280pxに縮小して /images/stones/scenes/<file>.webp に置く。
# 画像ファイルがまだない写真は、ページに出ない（build.py が飛ばす）。
_BYSA4 = "https://creativecommons.org/licenses/by-sa/4.0"
SCENES = {
    "tuff": [
        dict(file="oya-1", page="https://commons.wikimedia.org/wiki/File:Oya-saikutsujo-ato-2.jpg",
             author="Saigen Jiro", license="CC0", license_url="https://creativecommons.org/publicdomain/zero/1.0/", w=1280, h=849,
             alt="大谷石を切り出したあとの巨大な地下空間", caption="大谷石を切り出したあとの地下空間。下にいる人とくらべると、大きさがわかる"),
        dict(file="oya-2", page="https://commons.wikimedia.org/wiki/File:Inside_of_the_Oya_History_Museum_20251012d.jpg",
             author="掬茶", license="CC BY-SA 4.0", license_url=_BYSA4, w=1280, h=855,
             alt="青い光に照らされた大谷石の壁", caption="青い光に照らされた石の壁"),
        dict(file="oya-3", page="https://commons.wikimedia.org/wiki/File:Inside_of_the_Oya_History_Museum_20251012c.jpg",
             author="掬茶", license="CC BY-SA 4.0", license_url=_BYSA4, w=1280, h=855,
             alt="奥まで続く大谷石の地下の通路", caption="奥まで続く広い通路"),
    ],
}
