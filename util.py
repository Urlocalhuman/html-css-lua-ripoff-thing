from typing import NoReturn, Any
from matplotlib import colors as mcolors
import sys
from pystyle import Colors, Colorate
import traceback
from pygame import key

PURPLE = Colors.purple
RED = Colors.red
YELLOW = Colors.yellow

COLORS = mcolors.CSS4_COLORS

line = 0
section = "None"


def vl_err(err: str) -> NoReturn:
    print(Colorate.Color(RED, "Value exception has occured in program:"))
    print(Colorate.Color(PURPLE, f"{err} (section {section})",))
    sys.exit()
    return

def print_yellow(*args, **kw):
    print(YELLOW, *args, **kw)

def lua_err(e, lprint):
    lprint(f"An exception has occured: {e}")
    print(Colorate.Color(RED, traceback.format_exc()))

stage = 0
def _print(*a, **kw):
    if stage == 0:
        print(*a, **kw)


def merges(*strs, sep: None | str = None) -> str:
    str = ""
    if sep is None:
        sep = ""
    for i, s in enumerate(strs):
        str = f"{str}{sep if i > 0 else ""}{s}"
    return str

def gparse(value: str) -> tuple:
    #print("got", value)
    try:
        w, h = value.lower().split("x")
        return (int(w), int(h))
    except:
        vl_err(f"Value {value} is not a geometrical expression.")
    
def tobool(value: str | bool) -> bool:
    if type(value) == bool:
        return value
    
    match value.lower():
        case "true":
            return True
        case "false":
            return False
        case "1":
            return True
        case "0":
            return False
    if not value:
        return False
    vl_err(f"Value cannot be converted to a boolean.")

def hiddenv(value: str | bool):
    #v = tobool(value)
    #print(f"tobool '{value}' -> {v}")
    #return v
    #print(value)
    if type(value) == str and (value.isspace() or not value):
        return True
    return tobool(value)

def to_rgba(col: str) -> tuple:
    #print(f"{col} to rgba")
    #print(col)
    col = col.strip()
    cl = len(col)

    r = 0
    g = 0
    b = 0
    a = 255
    
    if col.startswith("#"):
        if cl > 7:
            vl_err(f"Invalid hex.")
        elif cl == 4:
            col = f"{col[1]*2}{col[2]*2}{col[3]*2}"
        elif cl < 7:
            vl_err(f"Invalid hex.")
        
        r = int(col[1:3], 16)
        g = int(col[3:5], 16)
        b = int(col[5:7], 16)
        a = 255
        
    elif col.startswith("rgb(") and col.endswith(")"):
        col = col.strip("rgb(")
        col = col.strip(")")
        rgbc = col.split(",")
        if len(rgbc) != 3:
            vl_err(f"Invalid rgb, requires 3 parts (has {len(rgbc)})")
            
        r = int(rgbc[0])
        g = int(rgbc[1])
        b = int(rgbc[2])
        a = 255
        
    elif col.startswith("rgba(") and col.endswith(")"):
        col = col.strip("rgba(")
        col = col.strip(")")
        rgbc = col.split(",")
        if len(rgbc) != 4:
            vl_err("Invalid rgba.")
            
        r = int(rgbc[0])
        g = int(rgbc[1])
        b = int(rgbc[2])
        a = int(rgbc[3])
        
    else:
        hexc = str(COLORS.get(col))
        if hexc == "None":
            vl_err("Invalid color")
        else:
            r, g, b, a = to_rgba(hexc)
        
    return (r, g, b, a)
    
default_font_sizes = {
    "xx-small": 8,
    "x-small": 12,
    "small": 16,
    "normal": 20,
    "medium": 28,
    "large": 36,
    "x-large": 40,
    "xx-large": 44,
}

unit_conversion = { # not to standard, will do later
    "px": 1,
    "in": 96,
    "cm": 37.8,
    "mm": 3.78,
}
        
def to_size(size: str, parent: None | Any = None, vl: None | str = None) -> int:
    #size = size.strip()
    if size.isdecimal():
        return int(size)
            
    if size in default_font_sizes.keys():
        return default_font_sizes[size]
    unit = size[-2:]
    if unit in unit_conversion.keys():
        return int( float(size[:-2]) * unit_conversion[unit] )
    vl_err(f"Invalid unit: {size}")
    
def in_bounds(pos: tuple[int, int], bbox: tuple[int, int, int, int]):
    x, y = pos
    bx, by, bxx, byy = bbox
    #print(pos, bbox)
    
    if bx <= x <= bxx and by <= y <= byy:
        return True
    return False

def class_generic(name: str):
    #print("run")
    c = {
        f"{name}": {},
        f"{name}:hover": {},
        f"{name}:active": {},
    }
    
    for _, subc in c.items():
        subc["_none"] = None # dump values that don't need processing here
        
        subc["color"] = "inherit"
        subc["_col"] = ()
        subc["background-color"] = "inherit"
        subc["_bkgc"] = ()
        
        subc["font-family"] = "inherit"
        subc["_fontf"] = ""
        subc["font-size"] = "inherit"
        subc["_fonts"] = 0
        
        subc["layout"] = "vertical"
        
        subc["border-color"] = "inherit"
        subc["_brdc"] = ()
        subc["border-thickness"] = "inherit"
        subc["_brdth"] = 0
        subc["border-radius"] = "inherit"
        subc["_brdr"] = 0
        
        subc["padding"] = "inherit"
        subc["padding-top"] = "inherit-padding"
        subc["padding-bottom"] = "inherit-padding"
        subc["padding-left"] = "inherit-padding"
        subc["padding-right"] = "inherit-padding"
        
        subc["_pad"] = 0
        subc["_padt"] = 0
        subc["_padb"] = 0
        subc["_padl"] = 0
        subc["_padr"] = 0
        
        subc["position"] = "relative"
        subc["_pos"] = "relative"
        subc["x"] = "0"
        subc["y"] = "0"
        subc["_x"] = 0
        subc["_y"] = 0
        subc["z-index"] = "0"
        subc["_zindex"] = 0
    return c

def class_button():
    c = class_generic("button")
    
    normal = c["button"]
    normal["background-color"] = "#f7f7f7" # 247
    normal["border-color"] = "#E6E6E6" # 230 (-17)
    normal["border-thickness"] = "2px"
    normal["border-radius"] = "4px"
    normal["padding"] = "5px"
    
    hover = c["button:hover"] = c["button"].copy()
    hover["background-color"] = "#cccccc" # 204
    hover["border-color"] = "#BBBBBB" # 187
    
    c["button:active"] = c["button"].copy()
    c["button:active"]["background-color"] = "#AAAAAA"
    c["button:active"]["border-color"] = "#999999"

    return c