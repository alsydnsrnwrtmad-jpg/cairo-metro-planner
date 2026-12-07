
# Line 1
blue_line_1 = [
    "Helwan",
    "Ain Helwan",
    "Helwan University",
    "Wadi Hof",
    "Hadayek Helwan",
    "El Maasara",
    "Tora El Asmant",
    "Kotsika",
    "Tora El Balad",
    "Maadi Barracks",
    "Maadi",
    "Hadayek El Maadi",
    "Dar El Salam",
    "El Zahraa",
    "Mar Girgis",
    "El Malek El Saleh",
    "Sayeda Zeinab",
    "Saad Zaghloul",
    "Sadat",
    "Gamal Abdel Nasser",
    "Ahmed Orabi",
    "Al Shohadaa",
    "Ghamra",
    "El Demerdash",
    "Manshiet El Sadr",
    "Kobri El Qobba",
    "Hammamat El Qobba",
    "Saray El Qobba",
    "Hadayek El Zeitoun",
    "Helmiet El Zeitoun",
    "El Matareya",
    "Ain Shams",
    "Ezbet El Nakhl",
    "El Marg",
    "New El Marg"
]

# Line 2
red_line_2 = [
    "Shubra El Kheima",
    "Kolleyet El Zeraa",
    "El Mazallat",
    "Khalafawy",
    "Saint Teresa",
    "Road El Farag",
    "Masarra",
    "Al Shohadaa",
    "Attaba",
    "Mohamed Naguib",
    "Sadat",
    "Opera",
    "Dokki",
    "El Bohouth",
    "Cairo University",
    "Faisal",
    "El Giza",
    "Omm El Masryeen",
    "Sakiat Mekki",
    "El Mounib"
]

# Line 3 - Main Route
green_line_3 = [
    "Adly Mansour",
    "El Haykestep",
    "Omar Ibn El Khattab",
    "Qobaa",
    "Hesham Barakat",
    "El Nozha",
    "Nadi El Shams",
    "Alf Maskan",
    "Heliopolis Square",
    "Haroun",
    "Al Ahram",
    "Koleyet El Banat",
    "Stadium",
    "Fair Zone",
    "Abbassia",
    "Abdou Pasha",
    "El Geish",
    "Bab El Shaaria",
    "Attaba",
    "Gamal Abdel Nasser",
    "Maspero",
    "Safaa Hegazy",
    "Kit Kat"
]

# Line 3 - Branches
line_3_branches = {
    "Rod El Farag": [
        "Kit Kat",
        "Sudan",
        "Imbaba",
        "El Bohy",
        "El Qawmia El Arabia",
        "Ring Road",
        "Rod El Farag Corridor"
    ],

    "Cairo University": [
        "Kit Kat",
        "Tawfikia",
        "Wadi El Nile",
        "Gamat El Dowal",
        "Boulak El Dakrour",
        "Cairo University"
    ]
}

# Interchange Stations
interchange_stations = {
    "Sadat": ["Line 1", "Line 2"],
    "Al Shohadaa": ["Line 1", "Line 2"],
    "Gamal Abdel Nasser": ["Line 1", "Line 3"],
    "Attaba": ["Line 2", "Line 3"],
    "Cairo University": ["Line 2", "Line 3"]
}

# All Lines
all_lines = [
    blue_line_1,
    red_line_2,
    green_line_3,
    *line_3_branches.values()
]
