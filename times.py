from metro_data import *
class times:

    # Travel time between consecutive stations (minutes)
    travel_times = {

        "Line 1": {
            ("Helwan", "Ain Helwan"): 4,
            ("Ain Helwan", "Helwan University"): 5,
            ("Helwan University", "Wadi Hof"): 6,
            ("Wadi Hof", "Hadayek Helwan"): 5,
            ("Hadayek Helwan", "El Maasara"): 6,
            ("El Maasara", "Tora El Asmant"): 5,
            ("Tora El Asmant", "Kotsika"): 4,
            ("Kotsika", "Tora El Balad"): 5,
            ("Tora El Balad", "Maadi Barracks"): 4,
            ("Maadi Barracks", "Maadi"): 4,
            ("Maadi", "Hadayek El Maadi"): 5,
            ("Hadayek El Maadi", "Dar El Salam"): 4,
            ("Dar El Salam", "El Zahraa"): 5,
            ("El Zahraa", "Mar Girgis"): 4,
            ("Mar Girgis", "El Malek El Saleh"): 4,
            ("El Malek El Saleh", "Sayeda Zeinab"): 5,
            ("Sayeda Zeinab", "Saad Zaghloul"): 4,
            ("Saad Zaghloul", "Sadat"): 4,
            ("Sadat", "Gamal Abdel Nasser"): 5,
            ("Gamal Abdel Nasser", "Ahmed Orabi"): 4,
            ("Ahmed Orabi", "Al Shohadaa"): 5,
            ("Al Shohadaa", "Ghamra"): 6,
            ("Ghamra", "El Demerdash"): 5,
            ("El Demerdash", "Manshiet El Sadr"): 4,
            ("Manshiet El Sadr", "Kobri El Qobba"): 5,
            ("Kobri El Qobba", "Hammamat El Qobba"): 4,
            ("Hammamat El Qobba", "Saray El Qobba"): 4,
            ("Saray El Qobba", "Hadayek El Zeitoun"): 5,
            ("Hadayek El Zeitoun", "Helmiet El Zeitoun"): 4,
            ("Helmiet El Zeitoun", "El Matareya"): 5,
            ("El Matareya", "Ain Shams"): 5,
            ("Ain Shams", "Ezbet El Nakhl"): 6,
            ("Ezbet El Nakhl", "El Marg"): 5,
            ("El Marg", "New El Marg"): 5,
        },

        "Line 2": {
            ("Shubra El Kheima", "Kolleyyet El Zeraa"): 5,
            ("Kolleyyet El Zeraa", "El Mazallat"): 4,
            ("El Mazallat", "Khalafawy"): 5,
            ("Khalafawy", "Saint Teresa"): 4,
            ("Saint Teresa", "Road El Farag"): 5,
            ("Road El Farag", "Masarra"): 4,
            ("Masarra", "Al Shohadaa"): 6,
            ("Al Shohadaa", "Attaba"): 5,
            ("Attaba", "Mohamed Naguib"): 4,
            ("Mohamed Naguib", "Sadat"): 5,
            ("Sadat", "Opera"): 4,
            ("Opera", "Dokki"): 6,
            ("Dokki", "El Bohouth"): 5,
            ("El Bohouth", "Cairo University"): 5,
            ("Cairo University", "Faisal"): 6,
            ("Faisal", "El Giza"): 5,
            ("El Giza", "Omm El Masryeen"): 4,
            ("Omm El Masryeen", "Sakiat Mekki"): 5,
            ("Sakiat Mekki", "El Mounib"): 6,
        },

        "Line 3": {
            ("Adly Mansour", "El Haykestep"): 6,
            ("El Haykestep", "Omar Ibn El Khattab"): 5,
            ("Omar Ibn El Khattab", "Qobaa"): 4,
            ("Qobaa", "Hesham Barakat"): 5,
            ("Hesham Barakat", "El Nozha"): 4,
            ("El Nozha", "Nadi El Shams"): 5,
            ("Nadi El Shams", "Alf Maskan"): 5,
            ("Alf Maskan", "Heliopolis Square"): 6,
            ("Heliopolis Square", "Haroun"): 4,
            ("Haroun", "Al Ahram"): 4,
            ("Al Ahram", "Koleyet El Banat"): 5,
            ("Koleyet El Banat", "Stadium"): 5,
            ("Stadium", "Fair Zone"): 4,
            ("Fair Zone", "Abbassia"): 6,
            ("Abbassia", "Abdou Pasha"): 5,
            ("Abdou Pasha", "El Geish"): 4,
            ("El Geish", "Bab El Shaaria"): 5,
            ("Bab El Shaaria", "Attaba"): 5,
            ("Attaba", "Gamal Abdel Nasser"): 4,
            ("Gamal Abdel Nasser", "Maspero"): 5,
            ("Maspero", "Safaa Hegazy"): 6,
            ("Safaa Hegazy", "Kit Kat"): 5,
        },

        # Branch 1
        "Line 3 - Rod El Farag": {
            ("Kit Kat", "Sudan"): 5,
            ("Sudan", "Imbaba"): 5,
            ("Imbaba", "El Bohy"): 4,
            ("El Bohy", "El Qawmia El Arabia"): 5,
            ("El Qawmia El Arabia", "Ring Road"): 6,
            ("Ring Road", "Rod El Farag Corridor"): 6,
        },

        # Branch 2
        "Line 3 - Cairo University": {
            ("Kit Kat", "Tawfikia"): 5,
            ("Tawfikia", "Wadi El Nile"): 4,
            ("Wadi El Nile", "Gamat El Dowal"): 5,
            ("Gamat El Dowal", "Boulak El Dakrour"): 6,
            ("Boulak El Dakrour", "Cairo University"): 5,
        }
    }

    # Transfer time between metro lines (minutes)
    transfer_times = {

        "Sadat": {
            ("Line 1", "Line 2"): 5,
            ("Line 2", "Line 1"): 5,
        },

        "Al Shohadaa": {
            ("Line 1", "Line 2"): 5,
            ("Line 2", "Line 1"): 5,
        },

        "Attaba": {
            ("Line 2", "Line 3"): 5,
            ("Line 3", "Line 2"): 5,
        },

        "Gamal Abdel Nasser": {
            ("Line 1", "Line 3"): 5,
            ("Line 3", "Line 1"): 5,
        },

        "Cairo University": {
            ("Line 2", "Line 3 - Cairo University"): 5,
            ("Line 3 - Cairo University", "Line 2"): 5,
        }
    }

