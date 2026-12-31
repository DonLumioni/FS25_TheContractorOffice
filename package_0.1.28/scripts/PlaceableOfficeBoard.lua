-- Writes live lists from The Contractor (by Ozz) on boards and screens:
--   jobs      its Jobs tab on the whiteboard, with who is on each job
--   notes     the same jobs as sticky notes on the job board, a column a day
--   supplies  its Supplies tab: supplies and bales in stock
--   parts     the storekeeper's screen: what FS25_AdvancedDamageSystem's
--             workshop needs, as The Contractor counts it
--   jobList   its Jobs tab again, for a computer screen
--   finances  its Finances tab: unpaid invoices, this year and the cash flow
--   overheads the overheads in its Finances tab
--   planner   its staff's holidays and training for the next 14 days
--   clock     the clocking-in machine: the time, and where everyone is
--   cards     the time cards beside it, in the IN and the OUT rack
--   control   the short version of The Contractors Control Centre, a mod of its
--             own, see PlaceableOfficeControl.lua; without it the jobList.
--             controlMap, controlJobs, controlAhead, controlHarvest and
--             controlCare show one part of it each
-- A screen can also take turns: layouts="home jobList supplies" shows each for
-- some minutes. "home" is the screen as the item's model has it.
-- Everything is read from The Contractor's own lists (TCJobList,
-- TCSupplyStock, TCADSStock), which every player's game has, so nothing is
-- saved or sent. A list is only read while somebody is near enough to read it.
-- The letters are shapes in the two i3d files.
PlaceableOfficeBoard = {}
PlaceableOfficeBoard.UPDATE_MS = 10000   -- how often a list is read, and a page turned
PlaceableOfficeBoard.DISTANCE = 35       -- metres
PlaceableOfficeBoard.UPDATE_SOONER = { clock = 1000, cards = 3000 }
PlaceableOfficeBoard.BY_HAND = { jobs = true, notes = true, planner = true, cards = true }   -- the others are screens
PlaceableOfficeBoard.SPACE = 0.40        -- widths are in capital heights
PlaceableOfficeBoard.reported = {}
PlaceableOfficeBoard.MINUTES = 5         -- real minutes, how long a screen that takes turns shows each list
PlaceableOfficeBoard.TURN_GAP = 0.0016   -- the picture is this far behind its text, in metres
PlaceableOfficeBoard.PICTURES = { supplies = "s_supplies", jobList = "s_jobs", parts = "s_stores", finances = "s_finances", overheads = "s_overheads" }
PlaceableOfficeBoard.numTurning = 0      -- so that screens near each other start with different lists
PlaceableOfficeBoard.SMALLEST = 0.60     -- a long text shrinks this far, then it is cut
PlaceableOfficeBoard.JOB_ROWS = 8
PlaceableOfficeBoard.NOTES = 4
PlaceableOfficeBoard.INVOICES = 4
PlaceableOfficeBoard.STOCK_ROWS = 10
-- The job board, in metres from the middle of its face: columns, rows and notes.
PlaceableOfficeBoard.COLUMNS = 5
PlaceableOfficeBoard.COLUMN_NOTES = 3
PlaceableOfficeBoard.COLUMN_WIDTH = 0.252
PlaceableOfficeBoard.NOTE = { width = 0.206, height = 0.186, top = 0.135, step = 0.220, head = 0.034 }
PlaceableOfficeBoard.PINS = { "pinRed", "pinBlue", "pinYellow", "pinGreen" }
-- In each file, squares in these colours come first and then the letters.
PlaceableOfficeBoard.STYLES = {
    screen = { file = "i3d/officeScreenText.i3d", colours = { white = 0, yellow = 1, grey = 2, green = 3, red = 4, track = 5 }, letters = {
        { "!", 0.626 }, { "\"", 0.715 }, { "#", 1.149 }, { "$", 0.954 }, { "%", 1.374 }, { "&", 1.196 }, { "'", 0.420 }, { "(", 0.627 },
        { ")", 0.627 }, { "*", 0.717 }, { "+", 1.149 }, { ",", 0.521 }, { "-", 0.569 }, { ".", 0.521 }, { "/", 0.501 }, { "0", 0.954 },
        { "1", 0.954 }, { "2", 0.954 }, { "3", 0.954 }, { "4", 0.954 }, { "5", 0.954 }, { "6", 0.954 }, { "7", 0.954 }, { "8", 0.954 },
        { "9", 0.954 }, { ":", 0.549 }, { ";", 0.549 }, { "<", 1.149 }, { "=", 1.149 }, { ">", 1.149 }, { "?", 0.796 }, { "@", 1.372 },
        { "A", 1.062 }, { "B", 1.046 }, { "C", 1.007 }, { "D", 1.139 }, { "E", 0.937 }, { "F", 0.937 }, { "G", 1.126 }, { "H", 1.148 },
        { "I", 0.510 }, { "J", 0.510 }, { "K", 1.063 }, { "L", 0.874 }, { "M", 1.365 }, { "N", 1.148 }, { "O", 1.166 }, { "P", 1.005 },
        { "Q", 1.166 }, { "R", 1.056 }, { "S", 0.988 }, { "T", 0.936 }, { "U", 1.114 }, { "V", 1.062 }, { "W", 1.513 }, { "X", 1.058 },
        { "Y", 0.993 }, { "Z", 0.995 }, { "[", 0.627 }, { "\\", 0.501 }, { "]", 0.627 }, { "^", 1.149 }, { "_", 0.686 }, { "`", 0.686 },
        { "a", 0.926 }, { "b", 0.982 }, { "c", 0.813 }, { "d", 0.982 }, { "e", 0.930 }, { "f", 0.597 }, { "g", 0.982 }, { "h", 0.977 },
        { "i", 0.470 }, { "j", 0.470 }, { "k", 0.912 }, { "l", 0.470 }, { "m", 1.429 }, { "n", 0.977 }, { "o", 0.942 }, { "p", 0.982 },
        { "q", 0.982 }, { "r", 0.676 }, { "s", 0.816 }, { "t", 0.656 }, { "u", 0.977 }, { "v", 0.894 }, { "w", 1.267 }, { "x", 0.885 },
        { "y", 0.894 }, { "z", 0.798 }, { "{", 0.977 }, { "|", 0.501 }, { "}", 0.977 }, { "~", 1.149 }, { "¡", 0.626 }, { "¢", 0.954 },
        { "£", 0.954 }, { "¤", 0.873 }, { "¥", 0.954 }, { "¦", 0.501 }, { "§", 0.686 }, { "¨", 0.686 }, { "©", 1.372 }, { "ª", 0.774 },
        { "«", 0.886 }, { "¬", 1.149 }, { "®", 1.372 }, { "¯", 0.686 }, { "°", 0.686 }, { "±", 1.149 }, { "²", 0.601 }, { "³", 0.601 },
        { "´", 0.686 }, { "µ", 1.009 }, { "¶", 0.873 }, { "·", 0.521 }, { "¸", 0.686 }, { "¹", 0.601 }, { "º", 0.774 }, { "»", 0.886 },
        { "¼", 1.420 }, { "½", 1.420 }, { "¾", 1.420 }, { "¿", 0.796 }, { "À", 1.062 }, { "Á", 1.062 }, { "Â", 1.062 }, { "Ã", 1.062 },
        { "Ä", 1.062 }, { "Å", 1.062 }, { "Æ", 1.488 }, { "Ç", 1.007 }, { "È", 0.937 }, { "É", 0.937 }, { "Ê", 0.937 }, { "Ë", 0.937 },
        { "Ì", 0.510 }, { "Í", 0.510 }, { "Î", 0.510 }, { "Ï", 0.510 }, { "Ð", 1.149 }, { "Ñ", 1.148 }, { "Ò", 1.166 }, { "Ó", 1.166 },
        { "Ô", 1.166 }, { "Õ", 1.166 }, { "Ö", 1.166 }, { "×", 1.149 }, { "Ø", 1.166 }, { "Ù", 1.114 }, { "Ú", 1.114 }, { "Û", 1.114 },
        { "Ü", 1.114 }, { "Ý", 0.993 }, { "Þ", 1.012 }, { "ß", 0.987 }, { "à", 0.926 }, { "á", 0.926 }, { "â", 0.926 }, { "ã", 0.926 },
        { "ä", 0.926 }, { "å", 0.926 }, { "æ", 1.437 }, { "ç", 0.813 }, { "è", 0.930 }, { "é", 0.930 }, { "ê", 0.930 }, { "ë", 0.930 },
        { "ì", 0.470 }, { "í", 0.470 }, { "î", 0.470 }, { "ï", 0.470 }, { "ð", 0.942 }, { "ñ", 0.977 }, { "ò", 0.942 }, { "ó", 0.942 },
        { "ô", 0.942 }, { "õ", 0.942 }, { "ö", 0.942 }, { "÷", 1.149 }, { "ø", 0.942 }, { "ù", 0.977 }, { "ú", 0.977 }, { "û", 0.977 },
        { "ü", 0.977 }, { "ý", 0.894 }, { "þ", 0.982 }, { "ÿ", 0.894 }, { "Ā", 1.062 }, { "ā", 0.926 }, { "Ă", 1.062 }, { "ă", 0.926 },
        { "Ą", 1.062 }, { "ą", 0.926 }, { "Ć", 1.007 }, { "ć", 0.813 }, { "Ĉ", 1.007 }, { "ĉ", 0.813 }, { "Ċ", 1.007 }, { "ċ", 0.813 },
        { "Č", 1.007 }, { "č", 0.813 }, { "Ď", 1.139 }, { "ď", 0.982 }, { "Đ", 1.149 }, { "đ", 0.982 }, { "Ē", 0.937 }, { "ē", 0.930 },
        { "Ĕ", 0.937 }, { "ĕ", 0.930 }, { "Ė", 0.937 }, { "ė", 0.930 }, { "Ę", 0.937 }, { "ę", 0.930 }, { "Ě", 0.937 }, { "ě", 0.930 },
        { "Ĝ", 1.126 }, { "ĝ", 0.982 }, { "Ğ", 1.126 }, { "ğ", 0.982 }, { "Ġ", 1.126 }, { "ġ", 0.982 }, { "Ģ", 1.126 }, { "ģ", 0.982 },
        { "Ĥ", 1.148 }, { "ĥ", 0.977 }, { "Ħ", 1.336 }, { "ħ", 1.084 }, { "Ĩ", 0.510 }, { "ĩ", 0.470 }, { "Ī", 0.510 }, { "ī", 0.470 },
        { "Ĭ", 0.510 }, { "ĭ", 0.470 }, { "Į", 0.510 }, { "į", 0.470 }, { "İ", 0.510 }, { "ı", 0.470 }, { "Ĳ", 1.021 }, { "ĳ", 0.940 },
        { "Ĵ", 0.510 }, { "ĵ", 0.470 }, { "Ķ", 1.063 }, { "ķ", 0.912 }, { "ĸ", 0.912 }, { "Ĺ", 0.874 }, { "ĺ", 0.470 }, { "Ļ", 0.874 },
        { "ļ", 0.470 }, { "Ľ", 0.874 }, { "ľ", 0.658 }, { "Ŀ", 0.874 }, { "ŀ", 0.764 }, { "Ł", 0.881 }, { "ł", 0.509 }, { "Ń", 1.148 },
        { "ń", 0.977 }, { "Ņ", 1.148 }, { "ņ", 0.977 }, { "Ň", 1.148 }, { "ň", 0.977 }, { "ŉ", 1.348 }, { "Ŋ", 1.148 }, { "ŋ", 0.977 },
        { "Ō", 1.166 }, { "ō", 0.942 }, { "Ŏ", 1.166 }, { "ŏ", 0.942 }, { "Ő", 1.166 }, { "ő", 0.942 }, { "Œ", 1.601 }, { "œ", 1.501 },
        { "Ŕ", 1.056 }, { "ŕ", 0.676 }, { "Ŗ", 1.056 }, { "ŗ", 0.676 }, { "Ř", 1.056 }, { "ř", 0.676 }, { "Ś", 0.988 }, { "ś", 0.816 },
        { "Ŝ", 0.988 }, { "ŝ", 0.816 }, { "Ş", 0.988 }, { "ş", 0.816 }, { "Š", 0.988 }, { "š", 0.816 }, { "Ţ", 0.936 }, { "ţ", 0.656 },
        { "Ť", 0.936 }, { "ť", 0.656 }, { "Ŧ", 0.936 }, { "ŧ", 0.656 }, { "Ũ", 1.114 }, { "ũ", 0.977 }, { "Ū", 1.114 }, { "ū", 0.977 },
        { "Ŭ", 1.114 }, { "ŭ", 0.977 }, { "Ů", 1.114 }, { "ů", 0.977 }, { "Ű", 1.114 }, { "ű", 0.977 }, { "Ų", 1.114 }, { "ų", 0.977 },
        { "Ŵ", 1.513 }, { "ŵ", 1.267 }, { "Ŷ", 0.993 }, { "ŷ", 0.894 }, { "Ÿ", 0.993 }, { "Ź", 0.995 }, { "ź", 0.798 }, { "Ż", 0.995 },
        { "ż", 0.798 }, { "Ž", 0.995 }, { "ž", 0.798 }, { "ſ", 0.597 }, { "Ά", 1.094 }, { "·", 0.521 }, { "Έ", 1.160 }, { "Ή", 1.384 },
        { "Ί", 0.773 }, { "Ό", 1.222 }, { "Ύ", 1.344 }, { "Ώ", 1.226 }, { "ΐ", 0.534 }, { "Α", 1.062 }, { "Β", 1.046 }, { "Γ", 0.874 },
        { "Δ", 1.062 }, { "Ε", 0.937 }, { "Ζ", 0.995 }, { "Η", 1.148 }, { "Θ", 1.166 }, { "Ι", 0.510 }, { "Κ", 1.063 }, { "Λ", 1.062 },
        { "Μ", 1.365 }, { "Ν", 1.148 }, { "Ξ", 0.867 }, { "Ο", 1.166 }, { "Π", 1.148 }, { "Ρ", 1.005 }, { "Σ", 0.937 }, { "Τ", 0.936 },
        { "Υ", 0.993 }, { "Φ", 1.166 }, { "Χ", 1.058 }, { "Ψ", 1.165 }, { "Ω", 1.166 }, { "Ϊ", 0.510 }, { "Ϋ", 0.993 }, { "ά", 0.942 },
        { "έ", 0.764 }, { "ή", 0.977 }, { "ί", 0.534 }, { "ΰ", 0.926 }, { "α", 0.942 }, { "β", 0.982 }, { "γ", 0.934 }, { "δ", 0.942 },
        { "ε", 0.764 }, { "ζ", 0.810 }, { "η", 0.977 }, { "θ", 0.942 }, { "ι", 0.534 }, { "κ", 0.975 }, { "λ", 0.868 }, { "μ", 1.009 },
        { "ν", 0.934 }, { "ξ", 0.810 }, { "ο", 0.942 }, { "π", 1.085 }, { "ρ", 0.982 }, { "ς", 0.813 }, { "σ", 1.068 }, { "τ", 0.875 },
        { "υ", 0.926 }, { "φ", 1.073 }, { "χ", 0.885 }, { "ψ", 1.089 }, { "ω", 1.192 }, { "ϊ", 0.534 }, { "ϋ", 0.926 }, { "ό", 0.942 },
        { "ύ", 0.926 }, { "ώ", 1.192 }, { "Ё", 0.937 }, { "Ђ", 1.205 }, { "Ѓ", 0.874 }, { "Є", 1.007 }, { "Ѕ", 0.988 }, { "І", 0.510 },
        { "Ї", 0.510 }, { "Ј", 0.510 }, { "Љ", 1.583 }, { "Њ", 1.550 }, { "Ћ", 1.205 }, { "Ќ", 1.121 }, { "Ѝ", 1.148 }, { "Ў", 1.058 },
        { "Џ", 1.148 }, { "А", 1.062 }, { "Б", 1.046 }, { "В", 1.046 }, { "Г", 0.874 }, { "Д", 1.222 }, { "Е", 0.937 }, { "Ж", 1.679 },
        { "З", 0.975 }, { "И", 1.148 }, { "Й", 1.148 }, { "К", 1.121 }, { "Л", 1.139 }, { "М", 1.365 }, { "Н", 1.148 }, { "О", 1.166 },
        { "П", 1.148 }, { "Р", 1.005 }, { "С", 1.007 }, { "Т", 0.936 }, { "У", 1.058 }, { "Ф", 1.360 }, { "Х", 1.058 }, { "Ц", 1.273 },
        { "Ч", 1.109 }, { "Ш", 1.695 }, { "Щ", 1.818 }, { "Ъ", 1.289 }, { "Ы", 1.421 }, { "Ь", 1.046 }, { "Э", 1.007 }, { "Ю", 1.610 },
        { "Я", 1.056 }, { "а", 0.926 }, { "б", 0.958 }, { "в", 0.868 }, { "г", 0.717 }, { "д", 1.108 }, { "е", 0.930 }, { "ж", 1.365 },
        { "з", 0.797 }, { "и", 0.961 }, { "й", 0.961 }, { "к", 0.931 }, { "л", 1.005 }, { "м", 1.121 }, { "н", 0.948 }, { "о", 0.942 },
        { "п", 0.948 }, { "р", 0.982 }, { "с", 0.813 }, { "т", 0.795 }, { "у", 0.894 }, { "ф", 1.361 }, { "х", 0.885 }, { "ц", 1.017 },
        { "ч", 0.942 }, { "ш", 1.457 }, { "щ", 1.516 }, { "ъ", 1.031 }, { "ы", 1.240 }, { "ь", 0.867 }, { "э", 0.813 }, { "ю", 1.334 },
        { "я", 0.881 }, { "ѐ", 0.930 }, { "ё", 0.930 }, { "ђ", 0.979 }, { "ѓ", 0.717 }, { "є", 0.813 }, { "ѕ", 0.816 }, { "і", 0.470 },
        { "ї", 0.470 }, { "ј", 0.470 }, { "љ", 1.360 }, { "њ", 1.311 }, { "ћ", 1.007 }, { "ќ", 0.931 }, { "ѝ", 0.961 }, { "ў", 0.894 },
        { "џ", 0.948 }, { "Ґ", 0.874 }, { "ґ", 0.717 }, { "Ș", 0.988 }, { "ș", 0.816 }, { "Ț", 0.936 }, { "ț", 0.656 }, { "ẞ", 1.229 },
        { "–", 0.686 }, { "—", 1.372 }, { "‘", 0.521 }, { "’", 0.521 }, { "“", 0.902 }, { "”", 0.902 }, { "„", 0.902 }, { "•", 0.877 },
        { "…", 1.372 }, { "€", 0.954 }, { "™", 1.372 },
    } },
    hand = { file = "i3d/officeHandText.i3d", colours = { black = 0, blue = 1, green = 2, red = 3, white = 4,
        noteYellow = 5, noteGreen = 6, noteBlue = 7, noteOrange = 8, noteWhite = 9, noteHead = 10, noteLine = 11, pinRed = 12, pinBlue = 13, pinYellow = 14, pinGreen = 15 }, letters = {
        { "!", 0.290 }, { "\"", 0.328 }, { "#", 0.773 }, { "$", 0.622 }, { "%", 0.830 }, { "&", 0.780 }, { "'", 0.162 }, { "(", 0.456 },
        { ")", 0.456 }, { "*", 0.502 }, { "+", 0.617 }, { ",", 0.274 }, { "-", 0.451 }, { ".", 0.274 }, { "/", 0.456 }, { "0", 0.622 },
        { "1", 0.622 }, { "2", 0.622 }, { "3", 0.622 }, { "4", 0.622 }, { "5", 0.600 }, { "6", 0.651 }, { "7", 0.617 }, { "8", 0.622 },
        { "9", 0.606 }, { ":", 0.274 }, { ";", 0.274 }, { "<", 0.617 }, { "=", 0.617 }, { ">", 0.617 }, { "?", 0.517 }, { "@", 0.889 },
        { "A", 0.707 }, { "B", 0.723 }, { "C", 0.660 }, { "D", 0.812 }, { "E", 0.739 }, { "F", 0.645 }, { "G", 0.683 }, { "H", 0.794 },
        { "I", 0.566 }, { "J", 0.436 }, { "K", 0.703 }, { "L", 0.589 }, { "M", 1.008 }, { "N", 0.856 }, { "O", 0.698 }, { "P", 0.647 },
        { "Q", 0.680 }, { "R", 0.752 }, { "S", 0.685 }, { "T", 0.633 }, { "U", 0.667 }, { "V", 0.678 }, { "W", 0.996 }, { "X", 0.725 },
        { "Y", 0.697 }, { "Z", 0.722 }, { "[", 0.456 }, { "\\", 0.456 }, { "]", 0.456 }, { "^", 0.617 }, { "_", 0.617 }, { "`", 0.488 },
        { "a", 0.617 }, { "b", 0.614 }, { "c", 0.503 }, { "d", 0.556 }, { "e", 0.462 }, { "f", 0.415 }, { "g", 0.503 }, { "h", 0.654 },
        { "i", 0.271 }, { "j", 0.295 }, { "k", 0.517 }, { "l", 0.246 }, { "m", 0.787 }, { "n", 0.635 }, { "o", 0.501 }, { "p", 0.523 },
        { "q", 0.521 }, { "r", 0.498 }, { "s", 0.484 }, { "t", 0.458 }, { "u", 0.512 }, { "v", 0.458 }, { "w", 0.715 }, { "x", 0.474 },
        { "y", 0.472 }, { "z", 0.436 }, { "{", 0.456 }, { "|", 0.456 }, { "}", 0.456 }, { "~", 0.617 }, { "¡", 0.290 }, { "¢", 0.622 },
        { "£", 0.622 }, { "¤", 0.622 }, { "¥", 0.622 }, { "¦", 0.456 }, { "§", 0.533 }, { "¨", 0.488 }, { "©", 0.686 }, { "ª", 0.484 },
        { "«", 0.893 }, { "¬", 0.643 }, { "®", 0.686 }, { "¯", 0.488 }, { "°", 0.391 }, { "±", 0.617 }, { "²", 0.443 }, { "³", 0.443 },
        { "´", 0.488 }, { "µ", 0.512 }, { "¶", 0.586 }, { "·", 0.259 }, { "¸", 0.488 }, { "¹", 0.443 }, { "º", 0.391 }, { "»", 0.979 },
        { "¼", 1.107 }, { "½", 1.107 }, { "¾", 1.107 }, { "¿", 0.517 }, { "À", 0.694 }, { "Á", 0.694 }, { "Â", 0.694 }, { "Ã", 0.694 },
        { "Ä", 0.694 }, { "Å", 0.694 }, { "Æ", 1.084 }, { "Ç", 0.667 }, { "È", 0.758 }, { "É", 0.758 }, { "Ê", 0.758 }, { "Ë", 0.758 },
        { "Ì", 0.553 }, { "Í", 0.553 }, { "Î", 0.553 }, { "Ï", 0.566 }, { "Ð", 0.799 }, { "Ñ", 0.783 }, { "Ò", 0.686 }, { "Ó", 0.686 },
        { "Ô", 0.686 }, { "Õ", 0.686 }, { "Ö", 0.686 }, { "×", 0.617 }, { "Ø", 0.686 }, { "Ù", 0.667 }, { "Ú", 0.667 }, { "Û", 0.667 },
        { "Ü", 0.667 }, { "Ý", 0.697 }, { "Þ", 0.653 }, { "ß", 0.550 }, { "à", 0.604 }, { "á", 0.604 }, { "â", 0.604 }, { "ã", 0.604 },
        { "ä", 0.604 }, { "å", 0.604 }, { "æ", 0.794 }, { "ç", 0.491 }, { "è", 0.450 }, { "é", 0.450 }, { "ê", 0.450 }, { "ë", 0.450 },
        { "ì", 0.259 }, { "í", 0.259 }, { "î", 0.259 }, { "ï", 0.259 }, { "ð", 0.483 }, { "ñ", 0.622 }, { "ò", 0.488 }, { "ó", 0.488 },
        { "ô", 0.488 }, { "õ", 0.488 }, { "ö", 0.488 }, { "÷", 0.617 }, { "ø", 0.488 }, { "ù", 0.512 }, { "ú", 0.512 }, { "û", 0.512 },
        { "ü", 0.512 }, { "ý", 0.472 }, { "þ", 0.523 }, { "ÿ", 0.472 }, { "Ā", 1.062 }, { "ā", 0.926 }, { "Ă", 0.694 }, { "ă", 0.926 },
        { "Ą", 1.062 }, { "ą", 0.926 }, { "Ć", 1.007 }, { "ć", 0.813 }, { "Ĉ", 1.007 }, { "ĉ", 0.813 }, { "Ċ", 1.007 }, { "ċ", 0.813 },
        { "Č", 1.007 }, { "č", 0.813 }, { "Ď", 1.139 }, { "ď", 0.982 }, { "Đ", 1.149 }, { "đ", 0.982 }, { "Ē", 0.937 }, { "ē", 0.930 },
        { "Ĕ", 0.937 }, { "ĕ", 0.930 }, { "Ė", 0.937 }, { "ė", 0.930 }, { "Ę", 0.937 }, { "ę", 0.930 }, { "Ě", 0.937 }, { "ě", 0.930 },
        { "Ĝ", 1.126 }, { "ĝ", 0.982 }, { "Ğ", 1.126 }, { "ğ", 0.982 }, { "Ġ", 1.126 }, { "ġ", 0.982 }, { "Ģ", 1.126 }, { "ģ", 0.982 },
        { "Ĥ", 1.148 }, { "ĥ", 0.977 }, { "Ħ", 1.336 }, { "ħ", 1.084 }, { "Ĩ", 0.510 }, { "ĩ", 0.470 }, { "Ī", 0.510 }, { "ī", 0.470 },
        { "Ĭ", 0.510 }, { "ĭ", 0.470 }, { "Į", 0.510 }, { "į", 0.470 }, { "İ", 0.510 }, { "ı", 0.259 }, { "Ĳ", 1.021 }, { "ĳ", 0.940 },
        { "Ĵ", 0.510 }, { "ĵ", 0.470 }, { "Ķ", 1.063 }, { "ķ", 0.912 }, { "ĸ", 0.912 }, { "Ĺ", 0.874 }, { "ĺ", 0.470 }, { "Ļ", 0.874 },
        { "ļ", 0.470 }, { "Ľ", 0.874 }, { "ľ", 0.658 }, { "Ŀ", 0.874 }, { "ŀ", 0.764 }, { "Ł", 0.881 }, { "ł", 0.509 }, { "Ń", 1.148 },
        { "ń", 0.977 }, { "Ņ", 1.148 }, { "ņ", 0.977 }, { "Ň", 1.148 }, { "ň", 0.977 }, { "ŉ", 1.348 }, { "Ŋ", 1.148 }, { "ŋ", 0.977 },
        { "Ō", 1.166 }, { "ō", 0.942 }, { "Ŏ", 1.166 }, { "ŏ", 0.942 }, { "Ő", 1.166 }, { "ő", 0.942 }, { "Œ", 1.084 }, { "œ", 0.748 },
        { "Ŕ", 1.056 }, { "ŕ", 0.676 }, { "Ŗ", 1.056 }, { "ŗ", 0.676 }, { "Ř", 1.056 }, { "ř", 0.676 }, { "Ś", 0.988 }, { "ś", 0.816 },
        { "Ŝ", 0.988 }, { "ŝ", 0.816 }, { "Ş", 0.988 }, { "ş", 0.816 }, { "Š", 0.988 }, { "š", 0.816 }, { "Ţ", 0.936 }, { "ţ", 0.656 },
        { "Ť", 0.936 }, { "ť", 0.656 }, { "Ŧ", 0.936 }, { "ŧ", 0.656 }, { "Ũ", 1.114 }, { "ũ", 0.977 }, { "Ū", 1.114 }, { "ū", 0.977 },
        { "Ŭ", 1.114 }, { "ŭ", 0.977 }, { "Ů", 1.114 }, { "ů", 0.977 }, { "Ű", 1.114 }, { "ű", 0.977 }, { "Ų", 1.114 }, { "ų", 0.977 },
        { "Ŵ", 1.513 }, { "ŵ", 1.267 }, { "Ŷ", 0.993 }, { "ŷ", 0.894 }, { "Ÿ", 0.993 }, { "Ź", 0.995 }, { "ź", 0.798 }, { "Ż", 0.995 },
        { "ż", 0.798 }, { "Ž", 0.995 }, { "ž", 0.798 }, { "ſ", 0.597 }, { "Ά", 1.094 }, { "·", 0.521 }, { "Έ", 1.160 }, { "Ή", 1.384 },
        { "Ί", 0.773 }, { "Ό", 1.222 }, { "Ύ", 1.344 }, { "Ώ", 1.226 }, { "ΐ", 0.534 }, { "Α", 1.062 }, { "Β", 1.046 }, { "Γ", 0.874 },
        { "Δ", 1.062 }, { "Ε", 0.937 }, { "Ζ", 0.995 }, { "Η", 1.148 }, { "Θ", 1.166 }, { "Ι", 0.510 }, { "Κ", 1.063 }, { "Λ", 1.062 },
        { "Μ", 1.365 }, { "Ν", 1.148 }, { "Ξ", 0.867 }, { "Ο", 1.166 }, { "Π", 1.148 }, { "Ρ", 1.005 }, { "Σ", 0.937 }, { "Τ", 0.936 },
        { "Υ", 0.993 }, { "Φ", 1.166 }, { "Χ", 1.058 }, { "Ψ", 1.165 }, { "Ω", 1.166 }, { "Ϊ", 0.510 }, { "Ϋ", 0.993 }, { "ά", 0.942 },
        { "έ", 0.764 }, { "ή", 0.977 }, { "ί", 0.534 }, { "ΰ", 0.926 }, { "α", 0.942 }, { "β", 0.982 }, { "γ", 0.934 }, { "δ", 0.942 },
        { "ε", 0.764 }, { "ζ", 0.810 }, { "η", 0.977 }, { "θ", 0.942 }, { "ι", 0.534 }, { "κ", 0.975 }, { "λ", 0.868 }, { "μ", 1.009 },
        { "ν", 0.934 }, { "ξ", 0.810 }, { "ο", 0.942 }, { "π", 1.085 }, { "ρ", 0.982 }, { "ς", 0.813 }, { "σ", 1.068 }, { "τ", 0.875 },
        { "υ", 0.926 }, { "φ", 1.073 }, { "χ", 0.885 }, { "ψ", 1.089 }, { "ω", 1.192 }, { "ϊ", 0.534 }, { "ϋ", 0.926 }, { "ό", 0.942 },
        { "ύ", 0.926 }, { "ώ", 1.192 }, { "Ё", 0.937 }, { "Ђ", 1.205 }, { "Ѓ", 0.874 }, { "Є", 1.007 }, { "Ѕ", 0.988 }, { "І", 0.510 },
        { "Ї", 0.510 }, { "Ј", 0.510 }, { "Љ", 1.583 }, { "Њ", 1.550 }, { "Ћ", 1.205 }, { "Ќ", 1.121 }, { "Ѝ", 1.148 }, { "Ў", 1.058 },
        { "Џ", 1.148 }, { "А", 1.062 }, { "Б", 1.046 }, { "В", 1.046 }, { "Г", 0.874 }, { "Д", 1.222 }, { "Е", 0.937 }, { "Ж", 1.679 },
        { "З", 0.975 }, { "И", 1.148 }, { "Й", 1.148 }, { "К", 1.121 }, { "Л", 1.139 }, { "М", 1.365 }, { "Н", 1.148 }, { "О", 1.166 },
        { "П", 1.148 }, { "Р", 1.005 }, { "С", 1.007 }, { "Т", 0.936 }, { "У", 1.058 }, { "Ф", 1.360 }, { "Х", 1.058 }, { "Ц", 1.273 },
        { "Ч", 1.109 }, { "Ш", 1.695 }, { "Щ", 1.818 }, { "Ъ", 1.289 }, { "Ы", 1.421 }, { "Ь", 1.046 }, { "Э", 1.007 }, { "Ю", 1.610 },
        { "Я", 1.056 }, { "а", 0.926 }, { "б", 0.958 }, { "в", 0.868 }, { "г", 0.717 }, { "д", 1.108 }, { "е", 0.930 }, { "ж", 1.365 },
        { "з", 0.797 }, { "и", 0.961 }, { "й", 0.961 }, { "к", 0.931 }, { "л", 1.005 }, { "м", 1.121 }, { "н", 0.948 }, { "о", 0.942 },
        { "п", 0.948 }, { "р", 0.982 }, { "с", 0.813 }, { "т", 0.795 }, { "у", 0.894 }, { "ф", 1.361 }, { "х", 0.885 }, { "ц", 1.017 },
        { "ч", 0.942 }, { "ш", 1.457 }, { "щ", 1.516 }, { "ъ", 1.031 }, { "ы", 1.240 }, { "ь", 0.867 }, { "э", 0.813 }, { "ю", 1.334 },
        { "я", 0.881 }, { "ѐ", 0.930 }, { "ё", 0.930 }, { "ђ", 0.979 }, { "ѓ", 0.717 }, { "є", 0.813 }, { "ѕ", 0.816 }, { "і", 0.470 },
        { "ї", 0.470 }, { "ј", 0.470 }, { "љ", 1.360 }, { "њ", 1.311 }, { "ћ", 1.007 }, { "ќ", 0.931 }, { "ѝ", 0.961 }, { "ў", 0.894 },
        { "џ", 0.948 }, { "Ґ", 0.874 }, { "ґ", 0.717 }, { "Ș", 0.988 }, { "ș", 0.816 }, { "Ț", 0.936 }, { "ț", 0.656 }, { "ẞ", 1.229 },
        { "–", 0.617 }, { "—", 0.783 }, { "‘", 0.162 }, { "’", 0.162 }, { "“", 0.369 }, { "”", 0.369 }, { "„", 0.369 }, { "•", 0.259 },
        { "…", 0.822 }, { "€", 0.622 }, { "™", 0.913 },
    } }
}

function PlaceableOfficeBoard.prerequisitesPresent(specializations)
    return true
end

function PlaceableOfficeBoard.registerXMLPaths(schema, basePath)
    -- one board, or several <screen> on one piece of furniture
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".officeBoard#root", "Node the text is placed under")
    for _, key in ipairs({ basePath .. ".officeBoard", basePath .. ".officeBoard.screen(?)" }) do
        schema:register(XMLValueType.STRING, key .. "#layout", "jobs, notes, jobList, supplies, parts, finances, overheads, planner, clock, cards, control, controlMap, controlJobs, controlAhead, controlHarvest or controlCare")
        schema:register(XMLValueType.STRING, key .. "#layouts", "Several layouts that take turns, with home for the model's own screen")
        schema:register(XMLValueType.FLOAT, key .. "#minutes", "How long each of them shows, in real minutes", PlaceableOfficeBoard.MINUTES)
        schema:register(XMLValueType.FLOAT, key .. "#tilt", "Leaning back, in degrees, for a face that isn't turned", 0)
        schema:register(XMLValueType.STRING, key .. "#translation", "Middle of the face, x y z in metres")
        schema:register(XMLValueType.FLOAT, key .. "#turn", "Turned about the upright axis, in degrees", 0)
        schema:register(XMLValueType.FLOAT, key .. "#width", "Width of the face", 1.2)
        schema:register(XMLValueType.FLOAT, key .. "#height", "Height of the face", 0.75)
    end
end

function PlaceableOfficeBoard.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateOfficeBoard", PlaceableOfficeBoard.updateOfficeBoard)
end

function PlaceableOfficeBoard.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableOfficeBoard)
    SpecializationUtil.registerEventListener(placeableType, "onUpdate", PlaceableOfficeBoard)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableOfficeBoard)
end

local function numbers(text)
    local values = {}
    for value in string.gmatch(text or "", "%S+") do
        table.insert(values, tonumber(value))
    end
    return values[1] or 0, values[2] or 0, values[3] or 0
end

-- Gives a board that takes turns its list of layouts and a picture to cover
-- the model's screen with. It shows the model's own screen until then.
local function loadTurns(self, board, layouts, minutes)
    local filename = Utils.getFilename(PlaceableOfficeLogo.OVERLAY, self.baseDirectory)
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(filename, false, false)
    if overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the picture for a screen")
        return
    end
    board.picture = clone(getChildAt(getChildAt(overlay, 0), PlaceableOfficeLogo.SHAPES.screen), false, false, false)
    board.pictureMaterial, board.pictureRequestId = getMaterial(board.picture, 0), requestId
    delete(overlay)
    link(board.root, board.picture)
    setTranslation(board.picture, 0, 0, -PlaceableOfficeBoard.TURN_GAP)
    setScale(board.picture, board.width, board.height, 1)
    setVisibility(board.root, false)
    board.turns = {}
    for layout in string.gmatch(layouts, "%S+") do
        table.insert(board.turns, layout)
    end
    board.turn = PlaceableOfficeBoard.numTurning % #board.turns
    PlaceableOfficeBoard.numTurning = PlaceableOfficeBoard.numTurning + 1
    board.turnMs = minutes * 60000
    board.shownMs = board.turnMs   -- the first turn comes with the first update
end

local function loadBoard(self, parent, key)
    local layout = self.xmlFile:getValue(key .. "#layout") or "jobs"
    local style = PlaceableOfficeBoard.STYLES[self.xmlFile:getValue(key .. "#layouts") == nil and PlaceableOfficeBoard.BY_HAND[layout] and "hand" or "screen"]
    local overlay, requestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(style.file, self.baseDirectory), false, false)
    if overlay == nil or overlay == 0 then
        Logging.warning("TheContractorOffice: could not load the letters for a board")
        return
    end
    local root = createTransformGroup("boardText")
    link(parent, root)
    setTranslation(root, numbers(self.xmlFile:getValue(key .. "#translation")))
    setRotation(root, -math.rad(self.xmlFile:getValue(key .. "#tilt", 0)), math.rad(self.xmlFile:getValue(key .. "#turn", 0)), 0)
    local board = { root = root, overlay = overlay, requestId = requestId, style = style, layout = layout, nodes = {}, page = 0,
        -- several boards placed together don't all work in the same moment
        wait = 500 + math.random(0, 1500),
        width = self.xmlFile:getValue(key .. "#width", 1.2),
        height = self.xmlFile:getValue(key .. "#height", 0.75) }
    table.insert(self.officeBoards, board)
    if PlaceableOfficeControl.PAGES[layout] ~= nil then   -- its page has colours of its own
        board.colours, board.coloursRequestId = g_i3DManager:loadSharedI3DFile(Utils.getFilename(PlaceableOfficeControl.COLOUR_FILE, self.baseDirectory), false, false)
        if board.colours == nil or board.colours == 0 then
            Logging.warning("TheContractorOffice: could not load the colours for a screen")
            board.colours, board.layout = nil, PlaceableOfficeControl.PAGES[layout].instead
        end
    end
    local layouts = self.xmlFile:getValue(key .. "#layouts")
    if layouts ~= nil then
        board.layout = "home"
        loadTurns(self, board, layouts, self.xmlFile:getValue(key .. "#minutes", PlaceableOfficeBoard.MINUTES))
    end
end

function PlaceableOfficeBoard:onLoad(savegame)
    if not self.isClient then
        return
    end
    local parent = self.xmlFile:getValue("placeable.officeBoard#root", nil, self.components, self.i3dMappings)
    if parent == nil then
        Logging.warning("TheContractorOffice: a board has no place for its text")
        return
    end
    self.officeBoards = {}
    self.xmlFile:iterate("placeable.officeBoard.screen", function(_, key)
        loadBoard(self, parent, key)
    end)
    if #self.officeBoards == 0 then
        loadBoard(self, parent, "placeable.officeBoard")
    end
end

function PlaceableOfficeBoard:onDelete()
    for _, board in ipairs(self.officeBoards or {}) do
        delete(board.overlay)
        g_i3DManager:releaseSharedI3DFile(board.requestId)
        if board.colours ~= nil then
            delete(board.colours)
            g_i3DManager:releaseSharedI3DFile(board.coloursRequestId)
        end
        if board.pictureRequestId ~= nil then
            g_i3DManager:releaseSharedI3DFile(board.pictureRequestId)
        end
    end
    self.officeBoards = nil
end

local function isNear(node)
    local camera = g_cameraManager ~= nil and g_cameraManager:getActiveCamera() or nil
    if camera == nil or camera == 0 then
        return true
    end
    local x, y, z = getWorldTranslation(node)
    local cx, cy, cz = getWorldTranslation(camera)
    return (x - cx) ^ 2 + (y - cy) ^ 2 + (z - cz) ^ 2 < PlaceableOfficeBoard.DISTANCE ^ 2
end

function PlaceableOfficeBoard:onUpdate(dt)
    if self.officeBoards == nil then
        return
    end
    self:raiseActive()
    for _, board in ipairs(self.officeBoards) do
        board.wait = board.wait - dt
        if board.turns ~= nil then
            local isDue = board.shownMs >= board.turnMs
            board.shownMs = board.shownMs + dt
            if not isDue and board.shownMs >= board.turnMs then
                board.wait = 0
            end
        end
        if board.wait <= 0 then
            local near = isNear(board.root)
            board.wait = near and (PlaceableOfficeBoard.UPDATE_SOONER[board.layout] or PlaceableOfficeBoard.UPDATE_MS) or 1000
            if near then
                self:updateOfficeBoard(board)
            end
        end
    end
end

-- Reading The Contractor's lists -------------------------------------------------

-- Runs a reader. The Contractor changes often, so a fault in reading it only
-- leaves the board with a message, and is written to the log once.
local function read(func, ...)
    local ok, result = pcall(func, ...)
    if ok then
        return result
    end
    if not PlaceableOfficeBoard.reported[tostring(result)] then
        PlaceableOfficeBoard.reported[tostring(result)] = true
        Logging.warning("TheContractorOffice: could not read The Contractor's lists: %s", tostring(result))
    end
    return nil
end

local function getContractor()
    return FS25_TheContractor, g_currentMission ~= nil and g_currentMission.TheContractor or nil
end

-- "Field 12", or the place The Contractor names when it isn't just a number.
function PlaceableOfficeBoard.getPlace(job)
    local place = tostring(job:getLocationText() or "")
    return tonumber(place) ~= nil and "Field " .. place or place
end

-- Who is on a job, and whether somebody is.
function PlaceableOfficeBoard.getCrew(job, staff, mod)
    local names = {}
    for _, id in ipairs(job:getWorkerIds()) do
        local worker = staff ~= nil and staff:getWorker(job.farmId, id) or nil
        if worker ~= nil then
            table.insert(names, tostring(mod.TheContractorStaff.getListName(worker)))
        end
    end
    if #names > 1 then   -- first names, so both fit
        for i, name in ipairs(names) do
            names[i] = string.match(name, "^%S+") or name
        end
    end
    if #names > 0 then
        return table.concat(names, " + "), true
    elseif job:isPostedOut() then
        return "Posted out", true
    elseif job:isWorkshop() then
        return "Workshop", true
    elseif job.state == mod.TheContractorJob.STATE.ACCEPTED then
        return "Not assigned", false
    end
    return tostring(job:getPlayerName()), true
end

-- The Jobs tab: { due, isToday, text, colour, crew, hasCrew }..., and the jobs.
function PlaceableOfficeBoard.getJobs(farmId)
    local mod, contractor = getContractor()
    local rows = {}
    local jobs = mod.TCJobList.build(contractor.Jobs:getAllJobs(farmId), "all")
    local today = g_currentMission.environment.currentMonotonicDay
    for _, job in ipairs(jobs) do
        local isReady = mod.TCJobList.isReadyNow(job)
        local day = isReady and job.deadlineDay or job.readyDay
        local isWorking = job.state == mod.TheContractorJob.STATE.IN_PROGRESS
        local row = { isToday = isReady and day ~= nil and day <= today, due = "", day = day or math.huge, id = job.id }
        if row.isToday then
            row.due = "Today"
        elseif day ~= nil then
            row.due = (isReady and "" or "From ") .. mod.TCCalendar.formatDayShort(day)
        end
        row.heading = row.due
        row.title, row.place = tostring(job:getListTitle()), PlaceableOfficeBoard.getPlace(job)
        row.text = string.format("%s - %s", row.title, row.place)
        local done = math.floor(job.completionPercentage or 0)
        row.done = done
        if done > 0 then
            row.due = string.format("%s %d%%", row.due, done)
        end
        row.colour = (isWorking or done > 0) and "green" or "blue"
        if isReady then
            row.crew, row.hasCrew = PlaceableOfficeBoard.getCrew(job, contractor.Staff, mod)
        else
            row.crew, row.hasCrew = "Not ready yet", true   -- The Contractor gives it nobody until then
        end
        if row.colour == "green" then
            row.note = "noteGreen"
        elseif not isReady then
            row.note = "noteWhite"
        elseif not row.hasCrew then
            row.note = "noteOrange"
        else
            row.note = (job:isPostedOut() or job:isWorkshop()) and "noteBlue" or "noteYellow"
        end
        table.insert(rows, row)
    end
    return { rows = rows, jobs = jobs }
end

-- What needs doing about the jobs, the most pressing first.
function PlaceableOfficeBoard.getNotes(farmId, list)
    local mod = getContractor()
    local notes, seen = {}, {}
    local function add(text)
        if text ~= nil and not seen[text] then
            seen[text] = true
            table.insert(notes, text)
        end
    end
    if #list.rows > PlaceableOfficeBoard.JOB_ROWS then
        add(string.format("%d more jobs booked", #list.rows - PlaceableOfficeBoard.JOB_ROWS))
    end
    local without = 0
    for _, row in ipairs(list.rows) do
        without = without + (row.hasCrew and 0 or 1)
    end
    if without > 0 then
        add(without == 1 and "1 job needs staff" or string.format("%d jobs need staff", without))
    end
    for _, job in ipairs(list.jobs) do
        add(job:getSupplyStatusText())
    end
    for _, supply in ipairs(read(mod.TCSupplyStock.getSupplies, farmId) or {}) do
        if supply.isLow and supply.amount > 0 then
            add("Low on " .. supply.title)
        end
    end
    if #notes == 0 then
        add(#list.rows == 0 and "Find some work!" or "All jobs covered")
    end
    return notes
end

-- "Farm tank", or "Farm tank +2" when it is in more places.
local function describePlaces(names)
    if #names == 0 then
        return ""
    end
    return #names == 1 and names[1] or string.format("%s +%d", names[1], #names - 1)
end

-- The Supplies tab: what there is first, then what has run out.
function PlaceableOfficeBoard.getSupplies(farmId)
    local mod = getContractor()
    local rows, empty = {}, {}
    for _, supply in ipairs(mod.TCSupplyStock.getSupplies(farmId)) do
        local names = {}
        for _, group in ipairs({ supply.storages, supply.pallets }) do
            for _, store in ipairs(group) do
                if store.amount > 0 then
                    table.insert(names, tostring(store.name))
                end
            end
        end
        local row = { name = supply.title, where = describePlaces(names), ratio = supply.ratio, isLow = supply.isLow }
        if #supply.heldJobs > 0 then
            row.chip = #supply.heldJobs == 1 and "1 job waiting" or string.format("%d jobs waiting", #supply.heldJobs)
            row.isLow, row.ratio = true, nil
        end
        if supply.amount > 0 then
            row.amount = mod.TCJobSupplies.formatQuantity(supply.fillTypeIndex, supply.amount)
            table.insert(rows, row)
        else
            row.amount, row.isEmpty = "None", #supply.heldJobs == 0
            table.insert(row.isEmpty and empty or rows, row)
        end
    end
    local bales = mod.TheContractorYardBales
    for fillTypeIndex, sizes in pairs(bales ~= nil and read(bales.getHoldings, farmId) or {}) do
        local count = 0
        for _, number in pairs(sizes) do
            count = count + number
        end
        if count > 0 then
            table.insert(rows, { name = string.format("%s bales", g_fillTypeManager:getFillTypeTitleByIndex(fillTypeIndex) or "?"),
                where = "", amount = tostring(count), isBales = true })
        end
    end
    -- pairs has no order of its own; the supplies stay as The Contractor has them
    for i, row in ipairs(rows) do
        row.order = i
    end
    table.sort(rows, function(a, b)
        if a.isBales ~= b.isBales then
            return not a.isBales
        elseif a.isBales then
            return a.name < b.name
        end
        return a.order < b.order
    end)
    for _, row in ipairs(empty) do
        table.insert(rows, row)
    end
    return rows
end

-- The two workshop views of the Supplies tab, or nil without the damage mod.
function PlaceableOfficeBoard.getParts(farmId)
    local mod = getContractor()
    local stock = mod.TCADSStock
    if not stock.isAvailable() then
        return nil
    end
    local rows = {}
    for _, item in ipairs(stock.getConsumableRows(farmId)) do
        local row = { name = item.name, where = "" }
        if item.fillTypeIndex ~= nil then
            row.amount = mod.TCJobSupplies.formatQuantity(item.fillTypeIndex, item.amount)
            row.where = item.tierText or ""
        else
            row.amount = string.format("%d", math.floor(item.amount))
        end
        if item.isUsed then
            row.chip = "Used"
        elseif item.capacity ~= nil then
            row.ratio = math.min(item.amount / item.capacity, 1)
            row.isLow = row.ratio < (mod.TCSupplyStock.LOW_RATIO or 0.2)
        end
        table.insert(rows, row)
    end
    for _, item in ipairs(stock.getPartBoxRows(farmId)) do
        local names = {}
        for _, fit in ipairs(item.fits) do
            table.insert(names, tostring(fit.vehicleName))
        end
        local row = { name = item.name, where = describePlaces(names), amount = string.format("%d", item.count) }
        if item.tierText ~= nil and item.tierText ~= "" then
            row.name = string.format("%s, %s", item.name, item.tierText)
        end
        if item.reserved ~= nil and item.reserved > 0 then
            row.chip = string.format("%d reserved", item.reserved)
        elseif item.isUsed then
            row.chip = "Used"
        end
        table.insert(rows, row)
    end
    return rows
end

-- Tomorrow's weather, for the ring on the whiteboard.
local function getTomorrow()
    local forecast = PlaceableOfficeWeather ~= nil and read(PlaceableOfficeWeather.getForecast, 2, false) or nil
    local name = forecast ~= nil and forecast.days[2].name or nil
    return name ~= nil and PlaceableOfficeWeather.TEXTS[name] .. " tomorrow" or "Check the weather!"
end

-- Everything a board shows, as a list of { text or bar, x, y, size, room, align, colour }.
-- x and y are parts of the width and height from the middle of the face.
function PlaceableOfficeBoard.getJobItems(farmId)
    local mod, contractor = getContractor()
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    -- the places the board's picture was drawn for, 1536 by 1024
    local function px(x) return x / 1536 - 0.5 end
    local function py(y) return 0.5 - y / 1024 end
    write(getTomorrow(), px(1310), py(700), 0.036, 260 / 1536, 0.5, "blue")
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil then
        write(mod == nil and "Needs The Contractor mod" or "No job list yet", px(230), py(225), 0.040, 600 / 1536, 0, "blue")
        return items
    end
    for i = 1, math.min(#list.rows, PlaceableOfficeBoard.JOB_ROWS) do
        local row = list.rows[i]
        local y = py(225 + (i - 1) * 84)
        write(row.due, px(66), y, 0.036, 172 / 1536, 0, row.isToday and "red" or "black")
        write(row.text, px(252), y, 0.040, 560 / 1536, 0, row.colour)
        write(row.crew, px(1094), y, 0.036, 252 / 1536, 1, row.hasCrew and "black" or "red")
    end
    if #list.rows == 0 then
        write("Nothing booked in", px(252), py(225), 0.040, 560 / 1536, 0, "blue")
    end
    for i, note in ipairs(read(PlaceableOfficeBoard.getNotes, farmId, list) or {}) do
        if i <= PlaceableOfficeBoard.NOTES then
            write("- " .. note, px(1150), py(290 + (i - 1) * 74), 0.036, 330 / 1536, 0, "black")
        end
    end
    return items
end

-- The jobs in columns, the first day first. A busy day goes on in the next
-- column, and what still doesn't fit is counted on the last note.
function PlaceableOfficeBoard.getColumns(rows)
    local sorted, columns = {}, {}
    for i, row in ipairs(rows) do
        table.insert(sorted, row)
        row.order = i
        row.sortDay = row.isToday and 0 or row.day
    end
    table.sort(sorted, function(a, b)
        if a.sortDay ~= b.sortDay then
            return a.sortDay < b.sortDay
        elseif a.heading ~= b.heading then
            return a.heading < b.heading
        end
        return a.order < b.order
    end)
    for _, row in ipairs(sorted) do
        local column = columns[#columns]
        if column == nil or column.heading ~= row.heading or #column.rows == PlaceableOfficeBoard.COLUMN_NOTES then
            column = { heading = row.heading, rows = {} }
            table.insert(columns, column)
        end
        table.insert(column.rows, row)
    end
    -- the last column takes all the later days
    local last = columns[PlaceableOfficeBoard.COLUMNS]
    while #columns > PlaceableOfficeBoard.COLUMNS do
        local column = table.remove(columns, PlaceableOfficeBoard.COLUMNS + 1)
        if column.heading ~= last.heading then
            last.heading = "Later"
        end
        for _, row in ipairs(column.rows) do
            table.insert(last.rows, row)
        end
    end
    local left = last ~= nil and #last.rows - PlaceableOfficeBoard.COLUMN_NOTES or 0
    if left > 0 then
        for _ = 0, left do
            table.remove(last.rows)
        end
        table.insert(last.rows, { title = string.format("+ %d more", left + 1), place = "jobs booked", crew = "", note = "noteWhite" })
    end
    return columns
end

-- The job board: a sticky note for each job, under the day it is due.
function PlaceableOfficeBoard.getNoteItems(farmId, width, height)
    local mod, contractor = getContractor()
    local items = {}
    local paper = PlaceableOfficeBoard.NOTE
    local function add(item, x, y, room, size, cx, cy, tilt)
        item.x, item.y, item.room, item.size = x / width, y / height, room / width, size / height
        item.cx, item.cy, item.tilt = cx, cy, tilt
        table.insert(items, item)
    end
    local function addNote(row, x, y)
        local seed = row.id ~= nil and tonumber(row.id) or 3
        local tilt = ((seed * 7) % 9 - 4) * 0.011
        local left, top = x - paper.width / 2, y + paper.height / 2
        add({ bar = 1, colour = row.note, z = -0.0070 }, left, y, paper.width, paper.height, x, y, tilt)
        add({ bar = 1, colour = "noteHead", z = -0.0052 }, left, top - paper.head / 2, paper.width, paper.head, x, y, tilt)
        add({ pin = true, colour = PlaceableOfficeBoard.PINS[seed % 4 + 1], z = -0.0052 }, x, top - 0.003, 0, 0, x, y, tilt)
        local function write(text, dy, size, colour)
            add({ text = text, align = 0.5, colour = colour, z = -0.0034 }, x, top - dy, paper.width - 0.016, size, x, y, tilt)
        end
        if row.id ~= nil then
            local more = row.when or (row.done or 0) > 0 and string.format("%d%% done", row.done) or nil
            write(string.format("JOB %s", row.id) .. (more ~= nil and " - " .. more or ""), 0.0225, 0.0135, "white")
        end
        write(row.title, 0.060, 0.0240, "blue")
        write(row.place, 0.104, 0.0190, "black")
        write(row.crew, 0.150, 0.0190, row.note == "noteOrange" and "red" or "black")
        for _, dy in ipairs({ 0.082, 0.126 }) do
            add({ bar = 1, colour = "noteLine", z = -0.0052 }, left + 0.012, top - dy, paper.width - 0.024, 0.0012, x, y, tilt)
        end
    end
    local function addMessage(title, place)
        addNote({ title = title, place = place, crew = "", note = "noteYellow" }, 0, paper.top)
    end
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil then
        addMessage(mod == nil and "Needs" or "No job list", mod == nil and "The Contractor mod" or "yet")
        return items
    elseif #list.rows == 0 then
        addMessage("No jobs booked", "Find some work!")
        return items
    end
    for i, column in ipairs(PlaceableOfficeBoard.getColumns(list.rows)) do
        local x = (i - (PlaceableOfficeBoard.COLUMNS + 1) / 2) * PlaceableOfficeBoard.COLUMN_WIDTH
        add({ text = column.heading, align = 0.5, colour = column.heading == "Today" and "red" or "black", z = 0.0014 },
            x, 0.285, PlaceableOfficeBoard.COLUMN_WIDTH - 0.020, 0.027, x, 0.285, 0)
        for k, row in ipairs(column.rows) do
            addNote({ id = row.id, when = column.heading == "Later" and row.heading or nil, done = row.done, title = string.gsub(row.title, "%s*%b()%s*$", "", 1), place = row.place, crew = row.crew, note = row.note },
                x, paper.top - (k - 1) * paper.step)
        end
    end
    return items
end

function PlaceableOfficeBoard.getStockItems(layout, farmId, page)
    local mod, contractor = getContractor()
    local isParts = layout == "parts"
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    write(isParts and "WORKSHOP STORES" or "SUPPLIES IN STOCK", -0.472, 0.437, 0.048, 0.60, 0, "yellow")
    local rows, problem = nil, nil
    if mod == nil or contractor == nil or mod.TCSupplyStock == nil or mod.TCADSStock == nil then
        problem = "Needs The Contractor mod"
    else
        rows = read(isParts and PlaceableOfficeBoard.getParts or PlaceableOfficeBoard.getSupplies, farmId)
        if rows == nil then
            problem = isParts and "No parts list: needs Advanced Damage System" or "No supplies list yet"
        elseif #rows == 0 then
            problem = "Nothing in stock"
        end
    end
    if problem ~= nil then
        write(problem, 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local perPage = PlaceableOfficeBoard.STOCK_ROWS
    local pages = math.ceil(#rows / perPage)
    page = page % pages
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.472, 0.437, 0.032, 0.25, 1, "white")
    end
    write("Item", -0.472, 0.340, 0.026, 0.3, 0, "yellow")
    write(isParts and "Type / fits" or "Where", -0.095, 0.340, 0.026, 0.2, 0, "yellow")
    write(isParts and "Level" or "Storage level", 0.150, 0.340, 0.026, 0.2, 0, "yellow")
    write("In stock", 0.472, 0.340, 0.026, 0.16, 1, "yellow")
    for i = 1, perPage do
        local row = rows[page * perPage + i]
        if row ~= nil then
            local y = 0.340 - i * 0.0735
            write(row.name, -0.472, y, 0.034, 0.360, 0, row.isEmpty and "grey" or "white")
            write(row.where, -0.095, y, 0.026, 0.225, 0, "grey")
            if row.chip ~= nil then
                write(row.chip, 0.150, y, 0.028, 0.170, 0, row.isLow and "red" or "yellow")
            elseif row.ratio ~= nil then
                table.insert(items, { bar = 1, x = 0.150, y = y, size = 0.024, room = 0.150, colour = "track" })
                table.insert(items, { bar = math.max(row.ratio, 0.01), x = 0.150, y = y, size = 0.024, room = 0.150, colour = row.isLow and "red" or "green" })
            end
            write(row.amount, 0.472, y, 0.034, 0.150, 1, row.isEmpty and "grey" or row.isLow and "red" or "white")
        end
    end
    local low = {}
    for _, row in ipairs(rows) do
        if row.isLow and not row.isEmpty then
            table.insert(low, row.name)
        end
    end
    if #low > 0 then
        write("Running low: " .. table.concat(low, ", "), -0.472, -0.455, 0.030, 0.944, 0, "red")
    else
        write("No low stock", -0.472, -0.455, 0.030, 0.944, 0, "green")
    end
    return items, pages
end

-- The computer screens ------------------------------------------------------------

-- A list of things to show with a function that writes text into it.
local function newScreen(title)
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    write(title, -0.472, 0.437, 0.048, 0.60, 0, "yellow")
    return items, write
end

-- The rows of one page, and how many pages there are.
local function getPage(rows, page, write)
    local perPage = PlaceableOfficeBoard.STOCK_ROWS
    local pages = math.max(math.ceil(#rows / perPage), 1)
    page = page % pages
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.472, 0.437, 0.032, 0.25, 1, "white")
    end
    local shown = {}
    for i = 1, perPage do
        table.insert(shown, rows[page * perPage + i])
    end
    return shown, pages
end

function PlaceableOfficeBoard.getJobListItems(farmId, page)
    local mod, contractor = getContractor()
    local items, write = newScreen("CONTRACTOR JOBS")
    local list = mod ~= nil and contractor ~= nil and mod.TCJobList ~= nil and read(PlaceableOfficeBoard.getJobs, farmId) or nil
    if list == nil or #list.rows == 0 then
        write(mod == nil and "Needs The Contractor mod" or list == nil and "No job list yet" or "Nothing booked in", 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local rows, pages = getPage(list.rows, page, write)
    write("Due", -0.472, 0.340, 0.026, 0.17, 0, "yellow")
    write("Job", -0.290, 0.340, 0.026, 0.3, 0, "yellow")
    write("Where", 0.035, 0.340, 0.026, 0.2, 0, "yellow")
    write("Who's on it", 0.255, 0.340, 0.026, 0.2, 0, "yellow")
    for i, row in ipairs(rows) do
        local y = 0.340 - i * 0.0735
        write(row.due, -0.472, y, 0.030, 0.172, 0, row.isToday and "red" or "white")
        write(row.title, -0.290, y, 0.032, 0.315, 0, row.colour == "green" and "green" or "white")
        write(row.place, 0.035, y, 0.028, 0.210, 0, "white")
        write(row.crew, 0.255, y, 0.030, 0.217, 0, row.hasCrew and "white" or "red")
    end
    write(table.concat(read(PlaceableOfficeBoard.getNotes, farmId, list) or {}, "   |   "), -0.472, -0.455, 0.030, 0.944, 0, "yellow")
    return items, pages
end

local function money(amount)
    return g_i18n:formatMoney(amount or 0, 0, true, true)
end

-- An invoice's due day in words, and whether it is late.
local function describeDue(mod, invoice, today)
    local STATUS = mod.TheContractorFinances.STATUS
    if invoice.status == STATUS.PURSUING then
        return "Being chased", true
    elseif invoice.status == STATUS.OVERDUE or invoice.dueDay < today then
        local days = math.max(today - invoice.dueDay, 1)
        return days == 1 and "1 day overdue" or string.format("%d days overdue", days), true
    end
    return invoice.dueDay == today and "Due today" or "Due " .. mod.TCCalendar.formatDayShort(invoice.dueDay), false
end

-- What the Finances tab shows, as MenuContractor works it out.
function PlaceableOfficeBoard.getFinances(farmId)
    local mod, contractor = getContractor()
    local finances, staff, STATUS = contractor.Finances, contractor.Staff, mod.TheContractorFinances.STATUS
    local farm = g_farmManager:getFarmById(farmId)
    local today = g_currentMission.environment.currentMonotonicDay
    local result = { balance = farm ~= nil and farm:getBalance() or 0, invoices = {}, year = {}, cash = {}, months = {} }
    for _, invoice in ipairs(finances:getOpenInvoices(farmId)) do
        local due, isLate = describeDue(mod, invoice, today)
        table.insert(result.invoices, { title = tostring(finances:getInvoiceTitle(invoice)), due = due, isLate = isLate, amount = invoice.amount })
    end
    local stats = finances:getYearStats(farmId)
    result.yearNumber = stats.year
    result.year = {
        { "Invoiced", stats.invoiced },
        { "Received", (stats.received or 0) + (stats.goodNews or 0) },
        { "Written off", stats.writtenOff },
        { "Wages & training", (stats.wages or 0) + (stats.training or 0) },
        { "Overheads", (stats.overheads or 0) + (stats.disposal or 0) },
        { "Claims, legal & fines", (stats.claims or 0) + (stats.legal or 0) + (stats.fines or 0) }
    }
    if (stats.insurancePayouts or 0) > 0 then
        table.insert(result.year, { "Insurance paid out", stats.insurancePayouts })
    end
    local overdue = finances:getTotal(farmId, STATUS.OVERDUE) + finances:getTotal(farmId, STATUS.PURSUING)
    result.cash = {
        { "Balance", result.balance, result.balance < 0 },
        { "Outstanding", finances:getTotal(farmId, STATUS.OUTSTANDING) },
        { "Overdue", overdue, overdue > 0 },
        { "Salary bill a month", staff:getWageBill(farmId) }
    }
    for i, row in ipairs(finances:getForecast(farmId)) do
        local month = mod.TCCalendar.formatMonth(row.periodIndex)
        table.insert(result.months, { name = i == 1 and month .. " (rest)" or month, income = row.income, wages = row.wages,
            overheads = row.overheads, net = row.income - row.wages - row.overheads })
    end
    return result
end

function PlaceableOfficeBoard.getFinanceItems(farmId)
    local mod, contractor = getContractor()
    local items, write = newScreen("FINANCES")
    local data = mod ~= nil and contractor ~= nil and contractor.Finances ~= nil and read(PlaceableOfficeBoard.getFinances, farmId) or nil
    if data == nil then
        write(mod == nil and "Needs The Contractor mod" or "No figures yet", 0, 0, 0.040, 0.9, 0.5, "white")
        return items
    end
    write("Balance " .. money(data.balance), 0.472, 0.437, 0.038, 0.45, 1, data.balance < 0 and "red" or "white")

    write("Unpaid invoices", -0.465, 0.318, 0.030, 0.40, 0, "yellow")
    local total = 0
    for i, invoice in ipairs(data.invoices) do
        total = total + invoice.amount
        if i <= PlaceableOfficeBoard.INVOICES then
            local y = 0.318 - i * 0.058
            write(invoice.title, -0.465, y, 0.028, 0.480, 0, "white")
            write(invoice.due, 0.040, y, 0.026, 0.230, 0, invoice.isLate and "red" or "grey")
            write(money(invoice.amount), 0.465, y, 0.028, 0.180, 1, "white")
        end
    end
    if #data.invoices == 0 then
        write("No unpaid invoices", -0.465, 0.260, 0.028, 0.480, 0, "grey")
    else
        write(money(total), 0.465, 0.318, 0.030, 0.25, 1, "yellow")
    end
    local more = #data.invoices - PlaceableOfficeBoard.INVOICES
    if more > 0 then
        write(string.format("and %d more", more), -0.465, 0.036, 0.022, 0.30, 0, "grey")
    end

    write(string.format("This year (Year %d)", data.yearNumber or 1), -0.465, -0.045, 0.030, 0.40, 0, "yellow")
    for i, row in ipairs(data.year) do
        local y = -0.050 - i * 0.058
        write(row[1], -0.465, y, 0.026, 0.265, 0, "grey")
        write(money(row[2]), -0.040, y, 0.026, 0.155, 1, "white")
    end

    write("Cash flow", 0.025, -0.045, 0.030, 0.40, 0, "yellow")
    for i, row in ipairs(data.cash) do
        local y = -0.050 - i * 0.050
        write(row[1], 0.025, y, 0.026, 0.265, 0, "grey")
        write(money(row[2]), 0.465, y, 0.026, 0.170, 1, row[3] and "red" or "white")
    end
    for _, column in ipairs({ { "In", 0.225 }, { "Wages", 0.305 }, { "Overheads", 0.385 }, { "Net", 0.465 } }) do
        write(column[1], column[2], -0.315, 0.020, 0.075, 1, "yellow")
    end
    for i, month in ipairs(data.months) do
        local y = -0.315 - i * 0.048
        write(month.name, 0.025, y, 0.022, 0.120, 0, "grey")
        write(money(month.income), 0.225, y, 0.022, 0.075, 1, "white")
        write(money(month.wages), 0.305, y, 0.022, 0.075, 1, "white")
        write(money(month.overheads), 0.385, y, 0.022, 0.075, 1, "white")
        write(money(month.net), 0.465, y, 0.022, 0.075, 1, month.net < 0 and "red" or "green")
    end
    return items
end

-- An overhead's name. The Contractor's own text, in the player's language, or
-- else English from this list.
PlaceableOfficeBoard.OVERHEADS = {
    employersLiability = "Employer's liability insurance",
    publicLiability = "Public liability insurance",
    tradeAssociation = "Agricultural Contractors' Association",
    legalExpenses = "Legal expenses insurance",
    healthSafety = "Health & safety programme",
    machineryInsurance = "Machinery insurance"
}
local function getOverheadName(mod, key)
    local modName = mod.TheContractor ~= nil and mod.TheContractor.modName or "FS25_TheContractor"
    for _, try in ipairs({ function() return mod.g_i18n:getText(key) end, function() return g_i18n:getText(key, modName) end }) do
        local ok, text = pcall(try)
        if ok and type(text) == "string" and text ~= "" and string.find(text, key, 1, true) == nil then
            return text
        end
    end
    local short = string.gsub(key, "^tc_overhead_", "")
    return PlaceableOfficeBoard.OVERHEADS[short] or short
end

-- The overheads, each with its status, billing, price a year and next charge.
function PlaceableOfficeBoard.getOverheads(farmId)
    local mod, contractor = getContractor()
    local overheads, class = contractor.Overheads, mod.TheContractorOverheads
    local rows = {}
    for _, definition in ipairs(overheads:getDefinitions()) do
        local state = overheads:getState(farmId, definition.key)
        local row = { name = getOverheadName(mod, definition.l10nKey), billing = "-", nextCharge = "-" }
        if state == nil or not state.enabled then
            row.status, row.colour = definition.mandatory and "Not needed" or "Not taken", "grey"
            row.price = class.getChargeAmount(overheads:getAnnualCost(farmId, definition), class.BILLING.ANNUAL)
            row.isOff = true
        else
            row.billing = state.billing == class.BILLING.ANNUAL and "Annual" or "Monthly"
            row.price = state.termCost
            if state.cancelled then
                row.status, row.colour = "Cancelled", "red"
            elseif not overheads:willRenew(farmId, definition, state) then
                row.status, row.colour = "Lapsing", "red"
            else
                row.status, row.colour = definition.mandatory and "Mandatory" or "Active", definition.mandatory and "yellow" or "green"
            end
            local period, amount = overheads:getNextCharge(farmId, definition, state)
            if period ~= nil then
                row.nextCharge = string.format("%s, %s", money(amount), mod.TCCalendar.formatMonth(period))
            end
        end
        table.insert(rows, row)
    end
    local stats = contractor.Finances:getYearStats(farmId)
    local nextMonth = overheads:getForecastForPeriod(farmId, mod.TCCalendar.getPeriodIndex() + 1)
    return { rows = rows, note = string.format("Paid this year: %s   |   Due next month: %s", money((stats.overheads or 0) + (stats.disposal or 0)), money(nextMonth)) }
end

function PlaceableOfficeBoard.getOverheadItems(farmId, page)
    local mod, contractor = getContractor()
    local items, write = newScreen("OVERHEADS")
    local data = mod ~= nil and contractor ~= nil and contractor.Overheads ~= nil and read(PlaceableOfficeBoard.getOverheads, farmId) or nil
    if data == nil then
        write(mod == nil and "Needs The Contractor mod" or "No figures yet", 0, 0, 0.040, 0.9, 0.5, "white")
        return items, 1
    end
    local rows, pages = getPage(data.rows, page, write)
    write("Overhead", -0.472, 0.340, 0.026, 0.3, 0, "yellow")
    write("Status", -0.090, 0.340, 0.026, 0.13, 0, "yellow")
    write("Billing", 0.055, 0.340, 0.026, 0.12, 0, "yellow")
    write("Price a year", 0.282, 0.340, 0.026, 0.13, 1, "yellow")
    write("Next charge", 0.472, 0.340, 0.026, 0.17, 1, "yellow")
    for i, row in ipairs(rows) do
        local y = 0.340 - i * 0.0735
        write(row.name, -0.472, y, 0.030, 0.370, 0, row.isOff and "grey" or "white")
        write(row.status, -0.090, y, 0.028, 0.135, 0, row.colour)
        write(row.billing, 0.055, y, 0.028, 0.110, 0, row.isOff and "grey" or "white")
        write(money(row.price), 0.282, y, 0.028, 0.110, 1, row.isOff and "grey" or "white")
        write(row.nextCharge, 0.472, y, 0.028, 0.178, 1, row.isOff and "grey" or "white")
    end
    write(data.note, -0.472, -0.455, 0.030, 0.944, 0, "yellow")
    return items, pages
end

-- The staff planner and the clocking-in machine ------------------------------------

-- The Contractor's word for a status, in the player's language.
local function getStatusText(mod, status)
    local key = "tc_staff_status_" .. tostring(status)
    for _, try in ipairs({ function() return mod.g_i18n:getText(key) end, function() return g_i18n:getText(key, mod.TheContractor.modName) end }) do
        local ok, text = pcall(try)
        if ok and type(text) == "string" and text ~= "" and string.find(text, key, 1, true) == nil then
            return text
        end
    end
    return tostring(status)
end

-- Everyone on the farm's books, agency temps too: { worker, name, status, place }...
-- status is what The Contractor's Staff tab says, place where their job is.
function PlaceableOfficeBoard.getStaff(farmId)
    local mod, contractor = getContractor()
    local places = {}
    for _, job in ipairs(contractor.Jobs:getAllJobs(farmId)) do
        if job.state == mod.TheContractorJob.STATE.ALLOCATED or job.state == mod.TheContractorJob.STATE.IN_PROGRESS then
            for _, id in ipairs(job:getCrewAndObserverIds()) do
                places[id] = PlaceableOfficeBoard.getPlace(job)
            end
        end
    end
    local staff = {}
    for _, worker in ipairs(contractor.Staff:getRoster(farmId)) do
        local status = mod.TheContractorWorkingHours.getDisplayStatus(worker)
        table.insert(staff, { worker = worker, name = tostring(mod.TheContractorStaff.getListName(worker)), status = status,
            text = getStatusText(mod, status), place = places[worker.id] })
    end
    table.sort(staff, function(a, b)
        if a.name ~= b.name then
            return a.name < b.name
        end
        return (a.worker.id or 0) < (b.worker.id or 0)
    end)
    return staff
end

-- The planner, in metres from the middle of its face, as its picture is drawn.
PlaceableOfficeBoard.PLANNER = { days = 14, rows = 10, left = -0.570, column = 0.1064, top = 0.355, row = 0.078, names = -0.930, legend = -0.490 }
PlaceableOfficeBoard.PLANS = {
    { key = "holiday", text = "Holiday", colour = "noteBlue", ink = "black" }, { key = "training", text = "Training", colour = "noteOrange", ink = "black" },
    { key = "sick", text = "Off sick", colour = "red", ink = "white" }, { key = "job", text = "On a job", colour = "noteGreen", ink = "black" },
    { key = "inWorkshop", text = "Workshop", colour = "noteYellow", ink = "black" }
}
-- What The Contractor's statuses count as today. Nobody knows ahead who will be
-- sick or which job they are on, so those only show for today.
PlaceableOfficeBoard.TODAY = { sick = "sick", holiday = "holiday", training = "training", inWorkshop = "inWorkshop",
    assigned = "job", observing = "job", driving = "job", cooldown = "job", atShow = "job" }

-- What somebody has on, day by day from today: a plan's key or false.
function PlaceableOfficeBoard.getPlan(person, today, days)
    local mod = getContractor()
    local worker, plan = person.worker, {}
    for i = 1, days do
        local day = today + i - 1
        local key = i == 1 and PlaceableOfficeBoard.TODAY[person.status] or false
        if not key and worker:isHolidayOn(day) then
            key = "holiday"
        elseif not key and mod.TheContractorHolidays.isTrainingOn(worker, day) then
            key = "training"
        end
        plan[i] = key
    end
    return plan
end

function PlaceableOfficeBoard.getPlannerItems(farmId, width, height, page)
    local mod, contractor = getContractor()
    local at, items = PlaceableOfficeBoard.PLANNER, {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x / width, y = y / height, size = size / height, room = room / width, align = align, colour = colour, z = 0.0036 })
    end
    local function bar(x, y, room, size, colour)
        table.insert(items, { bar = 1, x = x / width, y = y / height, size = size / height, room = room / width, colour = colour, z = 0.0018 })
    end
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or nil
    if staff == nil or #staff == 0 then
        write(mod == nil and "Needs The Contractor mod" or staff == nil and "No staff list yet" or "Nobody hired yet", 0, 0, 0.045, 1.4, 0.5, "blue")
        return items, 1
    end
    local today = g_currentMission.environment.currentMonotonicDay
    write(read(function() return mod.TCCalendar.formatPeriodIndex(mod.TCCalendar.getPeriodIndex()) end) or "", 0.915, 0.492, 0.042, 0.80, 1, "white")
    for i = 1, at.days do
        local text = i == 1 and "Today" or read(mod.TCCalendar.formatDayShort, today + i - 1) or ""
        write(text, at.left + (i - 0.5) * at.column, at.top + 0.032, i == 1 and 0.021 or 0.018, at.column - 0.010, 0.5, i == 1 and "red" or "black")
    end
    local pages = math.ceil(#staff / at.rows)
    page = page % pages
    for k = 1, at.rows do
        local person = staff[page * at.rows + k]
        if person ~= nil then
            local y = at.top - (k - 0.5) * at.row
            write(person.name, at.names, y, 0.027, at.left - at.names - 0.015, 0, "black")
            local plan, first = read(PlaceableOfficeBoard.getPlan, person, today, at.days) or {}, 1
            while first <= #plan do
                local last = first
                while plan[last + 1] ~= nil and plan[last + 1] == plan[first] do
                    last = last + 1
                end
                for _, kind in ipairs(PlaceableOfficeBoard.PLANS) do
                    if kind.key == plan[first] then
                        local x, room = at.left + (first - 1) * at.column + 0.005, (last - first + 1) * at.column - 0.010
                        bar(x, y, room, 0.052, kind.colour)
                        write(kind.key == "job" and person.place or kind.text, x + room / 2, y, 0.021, room - 0.008, 0.5, kind.ink)
                    end
                end
                first = last + 1
            end
        end
    end
    for i, kind in ipairs(PlaceableOfficeBoard.PLANS) do
        local x = at.names + (i - 1) * 0.300
        bar(x, at.legend, 0.050, 0.038, kind.colour)
        write(kind.text, x + 0.065, at.legend, 0.026, 0.220, 0, "black")
    end
    if pages > 1 then
        write(string.format("Page %d of %d", page + 1, pages), 0.925, at.legend, 0.022, 0.30, 1, "blue")
    end
    return items, pages
end

-- Not on the farm: their card is in the rack marked OUT.
PlaceableOfficeBoard.OUT = { sick = true, holiday = true, training = true, atShow = true, atHome = true, comingIn = true }
PlaceableOfficeBoard.CLOCK_ROWS = 5
PlaceableOfficeBoard.CLOCK_PAGE_MS = 6000

-- One page out of a list; the page follows the time, so that the clock can be
-- written again more often than its pages turn.
local function getTimedPage(rows, perPage)
    local pages = math.max(math.ceil(#rows / perPage), 1)
    local page = math.floor((g_time or 0) / PlaceableOfficeBoard.CLOCK_PAGE_MS) % pages
    local shown = {}
    for i = 1, perPage do
        table.insert(shown, rows[page * perPage + i])
    end
    return shown
end

-- The screen of the machine: the time, and where everyone is.
function PlaceableOfficeBoard.getClockItems(farmId)
    local mod, contractor = getContractor()
    local items = {}
    local function write(text, x, y, size, room, align, colour)
        table.insert(items, { text = text, x = x, y = y, size = size, room = room, align = align, colour = colour })
    end
    local minutes = math.floor((g_currentMission.environment.dayTime or 0) / 60000) % 1440
    write(string.format("%02d:%02d", math.floor(minutes / 60), minutes % 60), 0, 0.345, 0.200, 0.9, 0.5, "yellow")
    table.insert(items, { bar = 1, x = -0.45, y = 0.200, size = 0.008, room = 0.90, colour = "green" })
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or nil
    if staff == nil or #staff == 0 then
        write(mod == nil and "Needs The Contractor" or "No staff yet", 0, -0.12, 0.070, 0.9, 0.5, "white")
        return items
    end
    for i, person in ipairs(getTimedPage(staff, PlaceableOfficeBoard.CLOCK_ROWS)) do
        local y = 0.115 - (i - 1) * 0.130
        local isOut = PlaceableOfficeBoard.OUT[person.status]
        write(person.name, -0.45, y, 0.068, 0.48, 0, "white")
        write(person.place or person.text, 0.45, y, 0.062, 0.38, 1, isOut and "grey" or person.status == "idle" and "yellow" or "green")
    end
    return items
end

-- The time cards in the two racks, in metres from between them.
PlaceableOfficeBoard.CARDS = { columns = 2, rows = 4, rack = 0.44, step = 0.14, top = 0.252, down = 0.165, width = 0.108, height = 0.128, head = 0.032 }
function PlaceableOfficeBoard.getCardItems(farmId, width, height)
    local mod, contractor = getContractor()
    local at, items = PlaceableOfficeBoard.CARDS, {}
    local function add(item, x, y, room, size)
        item.x, item.y, item.room, item.size = x / width, y / height, room / width, size / height
        table.insert(items, item)
    end
    local staff = mod ~= nil and contractor ~= nil and contractor.Staff ~= nil and read(PlaceableOfficeBoard.getStaff, farmId) or {}
    local racks = { {}, {} }
    for _, person in ipairs(staff) do
        table.insert(racks[PlaceableOfficeBoard.OUT[person.status] and 2 or 1], person)
    end
    for r, people in ipairs(racks) do
        for i, person in ipairs(getTimedPage(people, at.columns * at.rows)) do
            local column, row = (i - 1) % at.columns, math.floor((i - 1) / at.columns)
            local x = (r == 1 and -1 or 1) * at.rack + (column - (at.columns - 1) / 2) * at.step
            local y = at.top - row * at.down
            add({ bar = 1, colour = "noteWhite", z = 0 }, x - at.width / 2, y, at.width, at.height)
            add({ bar = 1, colour = "red", z = 0.0018 }, x - at.width / 2, y + (at.height - at.head) / 2, at.width, at.head)
            add({ text = string.match(person.name, "^%S+") or person.name, align = 0.5, colour = "white", z = 0.0036 }, x, y + (at.height - at.head) / 2, at.width - 0.008, 0.019)
            for line = 1, 3 do
                add({ bar = 1, colour = "noteLine", z = 0.0018 }, x - at.width / 2 + 0.008, y + 0.032 - line * 0.017, at.width - 0.016, 0.0014)
            end
        end
    end
    return items
end

-- Drawing ------------------------------------------------------------------------

local function getLetterIndex(style)
    if style.index == nil then
        style.index = {}
        for i, letter in ipairs(style.letters) do
            style.index[letter[1]] = i
        end
    end
    return style.index
end

-- Splits a text into { shape or nil, width }, and its whole width.
local function measure(style, text)
    local index, line, width = getLetterIndex(style), {}, 0
    for letter in string.gmatch(text or "", "[%z\1-\127\194-\244][\128-\191]*") do
        local i = index[letter]
        local letterWidth = i ~= nil and style.letters[i][2] or PlaceableOfficeBoard.SPACE
        table.insert(line, { i, letterWidth })
        width = width + letterWidth
    end
    return line, width
end

-- How wide a text is, in capital heights.
function PlaceableOfficeBoard.getTextWidth(style, text)
    local _, width = measure(PlaceableOfficeBoard.STYLES[style], text)
    return width
end

-- Shrinks a long text a little, then cuts it.
local function fit(style, text, size, room)
    local line, width = measure(style, text)
    if width * size <= room then
        return line, width, size
    end
    local smallest = size * PlaceableOfficeBoard.SMALLEST
    if width * smallest <= room then
        return line, width, room / width
    end
    local dots, dotsWidth = measure(style, "...")
    while #line > 0 and (width + dotsWidth) * smallest > room do
        width = width - table.remove(line)[2]
    end
    for _, dot in ipairs(dots) do
        table.insert(line, dot)
    end
    return line, width + dotsWidth, smallest
end

-- Whether a turn has something to show: the lists need The Contractor, and
-- the workshop's also the damage mod.
local function hasTurn(layout)
    local mod, contractor = getContractor()
    if layout == "home" then
        return true
    elseif mod == nil or contractor == nil then
        return false
    end
    return layout ~= "parts" or mod.TCADSStock ~= nil and read(mod.TCADSStock.isAvailable) == true
end

-- Moves a screen that takes turns on to its next list.
local function takeTurn(self, board)
    board.shownMs = 0
    local layout = "home"
    for _ = 1, #board.turns do
        board.turn = board.turn % #board.turns + 1
        if hasTurn(board.turns[board.turn]) then
            layout = board.turns[board.turn]
            break
        end
    end
    if layout == board.layout then
        return
    end
    board.layout, board.page = layout, 0
    setVisibility(board.root, layout ~= "home")
    if layout ~= "home" then
        local filename = Utils.getFilename("images/art/" .. PlaceableOfficeBoard.PICTURES[layout] .. ".dds", self.baseDirectory)
        setMaterial(board.picture, setMaterialDiffuseMapFromFile(board.pictureMaterial, filename, true, true, false), 0)
    end
end

function PlaceableOfficeBoard:updateOfficeBoard(board)
    if board.turns ~= nil then
        if board.shownMs >= board.turnMs then
            takeTurn(self, board)
        end
        if board.layout == "home" then
            return
        end
    end
    local farmId = self:getOwnerFarmId()
    if self.propertyState == PlaceablePropertyState.CONSTRUCTION_PREVIEW or farmId == nil or farmId == 0 then
        farmId = g_currentMission:getFarmId()
    end
    local items, pages
    local layout, control = board.layout, PlaceableOfficeControl.PAGES[board.layout]
    local centre = control ~= nil and PlaceableOfficeControl.getCentre() or nil
    if centre ~= nil then
        local glance = read(centre.getGlance, centre)
        items, pages = read(PlaceableOfficeControl.getItems, glance, layout), 1
        if glance == nil then
            board.wait = PlaceableOfficeControl.READING_MS
        end
    end
    if items == nil and control ~= nil then
        layout = control.instead
    end
    if items ~= nil then
        board.page = 0
    elseif layout == "controlNone" then
        items, pages = PlaceableOfficeControl.getNoItems(), 1
    elseif layout == "jobs" then
        items, pages = PlaceableOfficeBoard.getJobItems(farmId), 1
    elseif layout == "notes" then
        items, pages = PlaceableOfficeBoard.getNoteItems(farmId, board.width, board.height), 1
    elseif layout == "jobList" then
        items, pages = PlaceableOfficeBoard.getJobListItems(farmId, board.page)
    elseif layout == "planner" then
        items, pages = PlaceableOfficeBoard.getPlannerItems(farmId, board.width, board.height, board.page)
    elseif layout == "clock" then
        items, pages = PlaceableOfficeBoard.getClockItems(farmId), 1
    elseif layout == "cards" then
        items, pages = PlaceableOfficeBoard.getCardItems(farmId, board.width, board.height), 1
    elseif layout == "finances" then
        items, pages = PlaceableOfficeBoard.getFinanceItems(farmId), 1
    elseif layout == "overheads" then
        items, pages = PlaceableOfficeBoard.getOverheadItems(farmId, board.page)
    else
        items, pages = PlaceableOfficeBoard.getStockItems(layout, farmId, board.page)
    end
    board.page = (board.page + 1) % pages

    local parts = {}
    for _, item in ipairs(items) do
        table.insert(parts, string.format("%s|%.2f|%.3f|%.3f|%s|%.3f|%.3f", item.text or "", item.bar or 0, item.x, item.y, item.colour, item.size or 0, item.room or 0))
    end
    local signature = table.concat(parts, "\n")
    if signature == board.signature then
        return
    end
    board.signature = signature
    for _, node in ipairs(board.nodes) do
        delete(node)
    end
    board.nodes = {}

    local shapes, style = getChildAt(board.overlay, 0), board.style
    local numColours = 0
    for _ in pairs(style.colours) do
        numColours = numColours + 1
    end
    local function getSquare(colour)
        if style.colours[colour] ~= nil then
            return getChildAt(shapes, style.colours[colour])
        end
        return getChildAt(getChildAt(board.colours, 0), PlaceableOfficeControl.COLOURS[colour])
    end
    local function add(item, shape, x, y, z, width, height)
        z = item.z or z
        if item.tilt ~= nil then   -- turned with its note, round the note's middle
            local c, s, dx, dy = math.cos(item.tilt), math.sin(item.tilt), x - item.cx, y - item.cy
            x, y = item.cx + dx * c - dy * s, item.cy + dx * s + dy * c
        end
        local node = clone(shape, false, false, false)
        link(board.root, node)
        setTranslation(node, x, y, z)
        if item.tilt ~= nil then
            setRotation(node, 0, 0, item.tilt)
        end
        setScale(node, width, height, 1)
        table.insert(board.nodes, node)
        return node
    end
    for i, item in ipairs(items) do
        local x, y, size, room = item.x * board.width, item.y * board.height, item.size * board.height, item.room * board.width
        if item.bar ~= nil then
            -- the squares are one metre, from their lower left corner
            add(item, getSquare(item.colour), x, y - size / 2, item.colour == "track" and 0 or 0.0008, room * item.bar, size)
        elseif item.pin then
            add(item, getSquare(item.colour), x, y, 0, 1, 1)
        else
            local material = getMaterial(getSquare(item.colour), 0)
            local line, width, letterSize = fit(style, item.text, size, room)
            x = x - width * letterSize * item.align
            for _, letter in ipairs(line) do
                if letter[1] ~= nil then
                    setMaterial(add(item, getChildAt(shapes, numColours + letter[1] - 1), x, y - letterSize / 2, 0.0008, letterSize, letterSize), material, 0)
                end
                x = x + letter[2] * letterSize
            end
        end
    end
end
