# Dataset de jugadores legendarios (aproximaciones documentadas).
# Los ratings (0-100) son estimaciones basadas en rasgos fisicos conocidos,
# no mediciones directas: serviran de aviso en la app.

FIELDS = (
    "nombre", "pais", "era", "posicion", "compatible", "altura_cm",
    "velocidad", "resistencia", "fuerza", "agilidad", "tecnica",
)

PLAYERS = [
    # --- Porteros ---
    {"nombre": "Lev Yashin", "pais": "URSS", "era": "1950-1970", "posicion": "GK", "compatible": ["GK"], "altura_cm": 185, "velocidad": 55, "resistencia": 60, "fuerza": 70, "agilidad": 88, "tecnica": 75},
    {"nombre": "Gordon Banks", "pais": "Inglaterra", "era": "1958-1977", "posicion": "GK", "compatible": ["GK"], "altura_cm": 191, "velocidad": 50, "resistencia": 58, "fuerza": 72, "agilidad": 82, "tecnica": 70},
    {"nombre": "Dino Zoff", "pais": "Italia", "era": "1961-1983", "posicion": "GK", "compatible": ["GK"], "altura_cm": 182, "velocidad": 45, "resistencia": 65, "fuerza": 70, "agilidad": 78, "tecnica": 72},
    {"nombre": "Peter Schmeichel", "pais": "Dinamarca", "era": "1984-2003", "posicion": "GK", "compatible": ["GK"], "altura_cm": 193, "velocidad": 52, "resistencia": 62, "fuerza": 85, "agilidad": 80, "tecnica": 68},
    {"nombre": "Gianluigi Buffon", "pais": "Italia", "era": "1995-2023", "posicion": "GK", "compatible": ["GK"], "altura_cm": 191, "velocidad": 55, "resistencia": 65, "fuerza": 80, "agilidad": 84, "tecnica": 70},
    {"nombre": "Iker Casillas", "pais": "Espana", "era": "1999-2019", "posicion": "GK", "compatible": ["GK"], "altura_cm": 185, "velocidad": 58, "resistencia": 62, "fuerza": 70, "agilidad": 92, "tecnica": 68},
    {"nombre": "Manuel Neuer", "pais": "Alemania", "era": "2004-actual", "posicion": "GK", "compatible": ["GK"], "altura_cm": 193, "velocidad": 60, "resistencia": 68, "fuerza": 82, "agilidad": 85, "tecnica": 82},
    # --- Centrales ---
    {"nombre": "Franz Beckenbauer", "pais": "Alemania", "era": "1964-1983", "posicion": "CB", "compatible": ["CB", "DM"], "altura_cm": 181, "velocidad": 68, "resistencia": 78, "fuerza": 74, "agilidad": 82, "tecnica": 92},
    {"nombre": "Franco Baresi", "pais": "Italia", "era": "1977-1997", "posicion": "CB", "compatible": ["CB"], "altura_cm": 176, "velocidad": 62, "resistencia": 80, "fuerza": 72, "agilidad": 80, "tecnica": 88},
    {"nombre": "Paolo Maldini", "pais": "Italia", "era": "1984-2009", "posicion": "CB", "compatible": ["CB", "LB"], "altura_cm": 187, "velocidad": 70, "resistencia": 82, "fuerza": 78, "agilidad": 82, "tecnica": 90},
    {"nombre": "Fabio Cannavaro", "pais": "Italia", "era": "1992-2011", "posicion": "CB", "compatible": ["CB"], "altura_cm": 176, "velocidad": 74, "resistencia": 78, "fuerza": 76, "agilidad": 82, "tecnica": 85},
    {"nombre": "Ronald Koeman", "pais": "Paises Bajos", "era": "1980-2000", "posicion": "CB", "compatible": ["CB", "DM"], "altura_cm": 181, "velocidad": 52, "resistencia": 72, "fuerza": 82, "agilidad": 76, "tecnica": 84},
    {"nombre": "Sergio Ramos", "pais": "Espana", "era": "2004-actual", "posicion": "CB", "compatible": ["CB"], "altura_cm": 184, "velocidad": 70, "resistencia": 76, "fuerza": 84, "agilidad": 80, "tecnica": 78},
    {"nombre": "Carles Puyol", "pais": "Espana", "era": "1999-2014", "posicion": "CB", "compatible": ["CB"], "altura_cm": 178, "velocidad": 72, "resistencia": 84, "fuerza": 84, "agilidad": 78, "tecnica": 76},
    {"nombre": "Virgil van Dijk", "pais": "Paises Bajos", "era": "2011-actual", "posicion": "CB", "compatible": ["CB"], "altura_cm": 193, "velocidad": 72, "resistencia": 76, "fuerza": 90, "agilidad": 78, "tecnica": 80},
    {"nombre": "Gaetano Scirea", "pais": "Italia", "era": "1972-1988", "posicion": "CB", "compatible": ["CB"], "altura_cm": 178, "velocidad": 66, "resistencia": 80, "fuerza": 70, "agilidad": 80, "tecnica": 88},
    # --- Laterales ---
    {"nombre": "Roberto Carlos", "pais": "Brasil", "era": "1991-2015", "posicion": "LB", "compatible": ["LB"], "altura_cm": 168, "velocidad": 95, "resistencia": 84, "fuerza": 82, "agilidad": 78, "tecnica": 80},
    {"nombre": "Philipp Lahm", "pais": "Alemania", "era": "2002-2019", "posicion": "LB", "compatible": ["LB", "RB", "CM"], "altura_cm": 170, "velocidad": 74, "resistencia": 88, "fuerza": 66, "agilidad": 86, "tecnica": 90},
    {"nombre": "Marcelo", "pais": "Brasil", "era": "2005-actual", "posicion": "LB", "compatible": ["LB"], "altura_cm": 174, "velocidad": 80, "resistencia": 76, "fuerza": 68, "agilidad": 82, "tecnica": 88},
    {"nombre": "Cafu", "pais": "Brasil", "era": "1989-2008", "posicion": "RB", "compatible": ["RB"], "altura_cm": 176, "velocidad": 88, "resistencia": 94, "fuerza": 74, "agilidad": 80, "tecnica": 84},
    {"nombre": "Dani Alves", "pais": "Brasil", "era": "2001-2023", "posicion": "RB", "compatible": ["RB"], "altura_cm": 172, "velocidad": 86, "resistencia": 88, "fuerza": 70, "agilidad": 82, "tecnica": 86},
    {"nombre": "Javier Zanetti", "pais": "Argentina", "era": "1993-2014", "posicion": "RB", "compatible": ["RB", "LB", "CM"], "altura_cm": 178, "velocidad": 78, "resistencia": 92, "fuerza": 76, "agilidad": 80, "tecnica": 82},
    {"nombre": "Lilian Thuram", "pais": "Francia", "era": "1990-2008", "posicion": "RB", "compatible": ["RB", "CB"], "altura_cm": 185, "velocidad": 76, "resistencia": 82, "fuerza": 84, "agilidad": 78, "tecnica": 78},
    # --- Mediocampistas ---
    {"nombre": "Lothar Matthaus", "pais": "Alemania", "era": "1979-2000", "posicion": "CM", "compatible": ["CM", "DM", "AM"], "altura_cm": 174, "velocidad": 76, "resistencia": 92, "fuerza": 84, "agilidad": 82, "tecnica": 88},
    {"nombre": "Frank Rijkaard", "pais": "Paises Bajos", "era": "1980-1995", "posicion": "DM", "compatible": ["DM", "CB", "CM"], "altura_cm": 188, "velocidad": 66, "resistencia": 82, "fuerza": 86, "agilidad": 78, "tecnica": 86},
    {"nombre": "Claude Makelele", "pais": "Francia", "era": "1991-2011", "posicion": "DM", "compatible": ["DM", "CM"], "altura_cm": 174, "velocidad": 70, "resistencia": 90, "fuerza": 74, "agilidad": 76, "tecnica": 84},
    {"nombre": "Xavi", "pais": "Espana", "era": "1998-2019", "posicion": "CM", "compatible": ["CM", "AM"], "altura_cm": 170, "velocidad": 62, "resistencia": 88, "fuerza": 62, "agilidad": 84, "tecnica": 97},
    {"nombre": "Andres Iniesta", "pais": "Espana", "era": "2002-2024", "posicion": "CM", "compatible": ["CM", "AM"], "altura_cm": 171, "velocidad": 70, "resistencia": 86, "fuerza": 62, "agilidad": 86, "tecnica": 97},
    {"nombre": "Zinedine Zidane", "pais": "Francia", "era": "1989-2006", "posicion": "AM", "compatible": ["AM", "CM"], "altura_cm": 185, "velocidad": 68, "resistencia": 78, "fuerza": 78, "agilidad": 86, "tecnica": 97},
    {"nombre": "Steven Gerrard", "pais": "Inglaterra", "era": "1998-2016", "posicion": "CM", "compatible": ["CM", "DM", "AM"], "altura_cm": 183, "velocidad": 74, "resistencia": 88, "fuerza": 84, "agilidad": 80, "tecnica": 88},
    {"nombre": "Luka Modric", "pais": "Croacia", "era": "2003-actual", "posicion": "CM", "compatible": ["CM", "AM"], "altura_cm": 172, "velocidad": 66, "resistencia": 92, "fuerza": 64, "agilidad": 84, "tecnica": 94},
    {"nombre": "Andrea Pirlo", "pais": "Italia", "era": "1995-2017", "posicion": "DM", "compatible": ["DM", "CM"], "altura_cm": 177, "velocidad": 56, "resistencia": 82, "fuerza": 66, "agilidad": 80, "tecnica": 94},
    {"nombre": "Kevin De Bruyne", "pais": "Belgica", "era": "2008-actual", "posicion": "AM", "compatible": ["AM", "CM"], "altura_cm": 181, "velocidad": 72, "resistencia": 84, "fuerza": 76, "agilidad": 84, "tecnica": 94},
    {"nombre": "N'Golo Kante", "pais": "Francia", "era": "2012-actual", "posicion": "DM", "compatible": ["DM", "CM"], "altura_cm": 168, "velocidad": 84, "resistencia": 96, "fuerza": 70, "agilidad": 80, "tecnica": 84},
    # --- Mediapuntas ---
    {"nombre": "Diego Maradona", "pais": "Argentina", "era": "1976-1997", "posicion": "AM", "compatible": ["AM"], "altura_cm": 165, "velocidad": 78, "resistencia": 74, "fuerza": 72, "agilidad": 98, "tecnica": 99},
    {"nombre": "Pele", "pais": "Brasil", "era": "1956-1977", "posicion": "AM", "compatible": ["AM", "ST"], "altura_cm": 173, "velocidad": 82, "resistencia": 84, "fuerza": 76, "agilidad": 94, "tecnica": 97},
    {"nombre": "Johan Cruyff", "pais": "Paises Bajos", "era": "1964-1984", "posicion": "AM", "compatible": ["AM", "LW", "ST"], "altura_cm": 178, "velocidad": 84, "resistencia": 82, "fuerza": 72, "agilidad": 90, "tecnica": 97},
    {"nombre": "Michel Platini", "pais": "Francia", "era": "1972-1987", "posicion": "AM", "compatible": ["AM", "CM"], "altura_cm": 179, "velocidad": 60, "resistencia": 76, "fuerza": 68, "agilidad": 84, "tecnica": 94},
    {"nombre": "Ronaldinho", "pais": "Brasil", "era": "1998-2015", "posicion": "AM", "compatible": ["AM", "LW"], "altura_cm": 182, "velocidad": 84, "resistencia": 72, "fuerza": 74, "agilidad": 90, "tecnica": 96},
    {"nombre": "Kaka", "pais": "Brasil", "era": "2001-2017", "posicion": "AM", "compatible": ["AM", "CM"], "altura_cm": 186, "velocidad": 90, "resistencia": 84, "fuerza": 74, "agilidad": 86, "tecnica": 92},
    # --- Extremos ---
    {"nombre": "Lionel Messi", "pais": "Argentina", "era": "2004-actual", "posicion": "RW", "compatible": ["RW", "LW", "AM", "ST"], "altura_cm": 170, "velocidad": 88, "resistencia": 78, "fuerza": 66, "agilidad": 96, "tecnica": 99},
    {"nombre": "Cristiano Ronaldo", "pais": "Portugal", "era": "2002-actual", "posicion": "LW", "compatible": ["LW", "RW", "ST"], "altura_cm": 187, "velocidad": 94, "resistencia": 84, "fuerza": 88, "agilidad": 84, "tecnica": 92},
    {"nombre": "Garrincha", "pais": "Brasil", "era": "1953-1972", "posicion": "RW", "compatible": ["RW", "LW"], "altura_cm": 169, "velocidad": 92, "resistencia": 70, "fuerza": 64, "agilidad": 90, "tecnica": 96},
    {"nombre": "George Best", "pais": "Irlanda del Norte", "era": "1963-1984", "posicion": "LW", "compatible": ["LW", "RW", "AM"], "altura_cm": 175, "velocidad": 86, "resistencia": 74, "fuerza": 68, "agilidad": 88, "tecnica": 94},
    {"nombre": "Kylian Mbappe", "pais": "Francia", "era": "2015-actual", "posicion": "LW", "compatible": ["LW", "RW", "ST"], "altura_cm": 178, "velocidad": 97, "resistencia": 84, "fuerza": 76, "agilidad": 84, "tecnica": 90},
    {"nombre": "Ryan Giggs", "pais": "Gales", "era": "1990-2014", "posicion": "LW", "compatible": ["LW", "RW"], "altura_cm": 180, "velocidad": 88, "resistencia": 88, "fuerza": 68, "agilidad": 82, "tecnica": 88},
    # --- Delanteros ---
    {"nombre": "Ronaldo Nazario", "pais": "Brasil", "era": "1993-2011", "posicion": "ST", "compatible": ["ST"], "altura_cm": 183, "velocidad": 96, "resistencia": 78, "fuerza": 82, "agilidad": 90, "tecnica": 96},
    {"nombre": "Marco van Basten", "pais": "Paises Bajos", "era": "1981-1993", "posicion": "ST", "compatible": ["ST"], "altura_cm": 188, "velocidad": 76, "resistencia": 74, "fuerza": 86, "agilidad": 86, "tecnica": 95},
    {"nombre": "Thierry Henry", "pais": "Francia", "era": "1994-2014", "posicion": "ST", "compatible": ["ST", "LW"], "altura_cm": 188, "velocidad": 92, "resistencia": 84, "fuerza": 80, "agilidad": 86, "tecnica": 93},
    {"nombre": "Gerd Muller", "pais": "Alemania", "era": "1963-1981", "posicion": "ST", "compatible": ["ST"], "altura_cm": 176, "velocidad": 74, "resistencia": 74, "fuerza": 80, "agilidad": 82, "tecnica": 94},
    {"nombre": "Ferenc Puskas", "pais": "Hungria", "era": "1943-1966", "posicion": "ST", "compatible": ["ST"], "altura_cm": 172, "velocidad": 72, "resistencia": 76, "fuerza": 76, "agilidad": 86, "tecnica": 94},
    {"nombre": "Romario", "pais": "Brasil", "era": "1985-2009", "posicion": "ST", "compatible": ["ST"], "altura_cm": 169, "velocidad": 84, "resistencia": 72, "fuerza": 68, "agilidad": 86, "tecnica": 94},
    {"nombre": "Eusebio", "pais": "Portugal", "era": "1957-1979", "posicion": "ST", "compatible": ["ST"], "altura_cm": 175, "velocidad": 90, "resistencia": 84, "fuerza": 76, "agilidad": 86, "tecnica": 93},
    {"nombre": "Robert Lewandowski", "pais": "Polonia", "era": "2008-actual", "posicion": "ST", "compatible": ["ST"], "altura_cm": 185, "velocidad": 78, "resistencia": 86, "fuerza": 84, "agilidad": 84, "tecnica": 93},
]
