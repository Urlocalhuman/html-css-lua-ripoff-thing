
import pygame
from main import styler
import util
import os

class UIobject:
    
    SUPPORTS_CONTAINING = False
    
    def __init__(self, parent: "UIobject", uiclass: str, style: styler, id: str, inline_style) -> None:
        self.attributes = {}
        self.allowedattrs = {
            "hidden": "False",
            "class": [],
            "width": "-1", "height": "-1"
        }
        
        def splitclass(clss: str | list):
            if isinstance(clss, list):
                return clss
            clss1 = clss.split(",")
            clss2 = []
            for cls in clss1:
                clss2.append(cls.strip())
            return clss2
        
        def pchk(value: str | int, p):
            if isinstance(value, int):
                return value
            elif value.endswith("%"):
               prc = value[:-1]
               prc = float(prc)/100
               return int(round(getattr(self.parent, p)*prc))
            else:
                if value.startswith("-"):
                    return -util.to_size(value[1:])
                return util.to_size(value)
        
        self.convert = {
            "hidden": util.hiddenv,
            "class": splitclass,
            "width": lambda v: pchk(v , "width"),
            "height": lambda v: pchk(v, "height")
        }
        
        self.bbox = (0, 0, 0, 0)
        self.x = 0
        self.y = 0
        self.width = 0
        self.height = 0
        self.parent = parent
        self.styler = style
        
        self.id = id
        
        self.uiclass = uiclass
        self.inline_style = inline_style
        self._style = {}
        
        self.bindings: dict[str, list] = {}
        self.active = False
        self.hv = False
        
    def resolve_style(self, a=""):
        #print(a)
        _style = self._style.copy()
        
        _style.update(self.styler.classes[f"body{a}"])
        _style.update(self.styler.classes[self.uiclass+a])
        self._resolve_inherits(_style, a)
        
        for cls in self.attributes[f"class"]:
            _style |= self.styler.customclasses.get(cls+a, {})
        
        _style.update(self.styler.idclasses.get(self.id+a, {}))
        _style.update(self.inline_style)
        self.styler.process_style(_style)
        self.padding_fix(_style)
        #util._print("Updated:")
        #util._print(f"From classes: {self.styler.customclasses}")
        #util._print(f"From id: {self.styler.idclasses}")
        #util._print(f"From inline: {self.inline_style}")
        #util._print(f"Result: {_style}")
        return _style
        
    def _resolve_inherits(self, style, a=""):
        pullfrom = self.styler.classes["body"]
        if self.parent is not None:
            """
            if a == ":hover":
                pullfrom = self.parent._style_hover
            elif a == ":active":
                pullfrom = self.parent._style_active
            else: """
            pullfrom = self.parent._style
            
        for stl, value in style.items():
            if isinstance(value, str) and value.startswith("inherit"):
                if value.startswith("inherit-"):
                    ifrom = value[8:]
                    style[stl] = pullfrom[ifrom]
                else:
                    style[stl] = pullfrom[stl]
        
    def _apply_attrs(self, attrs, internal=True):
        keys = [*self.allowedattrs]
        for attr, value in attrs.items():
            if attr in keys:
                value2 = value
                if attr in self.convert:
                    value2 = self.convert[attr](value)
                    #print(f"converted {attr}:{value} -> {value2} using {self.convert[attr].__name__}", end=None)
                self.attributes[attr] = value2
                keys.remove(attr)
            else:
                util.vl_err(f"Invalid attribute for element: {attr}")
        
        for k in keys: # remaining keys
            value = self.allowedattrs[k]
            if k in self.convert:
                value = self.convert[k](value)
            self.attributes[k] = value
            
        self._style = self.resolve_style()
        self._style_active = self.resolve_style(":active")
        self._style_hover = self.resolve_style(":hover")
        self._resolve_inherits(self._style)
        if internal: self.calculate_pos()

    def calculate_pos(self):
        if self._style["_pos"] == "absolute":
            self.x = self._style["_x"]
            self.y = self._style["_y"]
            self.bbox = (
                self.x,
                self.y,
                self.x+self.width,
                self.y+self.height
            )
            
    def padding_fix(self, style):
        pad = style["_pad"]
        if style["_padt"] == 0: style["_padt"] = pad
        if style["_padb"] == 0: style["_padb"] = pad
        if style["_padl"] == 0: style["_padl"] = pad
        if style["_padr"] == 0: style["_padr"] = pad
            
    def insert_widget(self, widget: "UIobject"):
        pass
   
    def render(self, screen):
        pass
    
    def init2(self):
        pass

    def layout_children(self):
        pass

    def k_mousedown(self, pos, button):
        self.active = True
        self.init2()
    
    def k_mouseup(self, button):
        binds = self.bindings.get("onclick", [])
        for b in binds:
            b()
        self.active = False
        self.init2()

    def hover(self, pos):
        self.hv = True
        self.init2()
    
    def unhover(self):
        self.hv = False
        self.init2()
        
    def __repr__(self) -> str:
        return f"{self.uiclass} object at {self.bbox}"

    def k_keydown(self, key):
        pass
    
    def k_keyup(self, key):
        pass

class luahookobj:
    def __init__(self, obj: UIobject) -> None:
        self._obj = obj
        
    def getAttr(self, n: str):
        return self._obj.attributes.get(n)
        
    def getStyle(self, n: str):
        return self._obj._style.get(n)
    
    def setAttr(self, n: str, v: str):
        self._obj._apply_attrs(self._obj.attributes | {n: v}, False)
        self._obj.init2() # re-render
        self._obj.parent.layout_children() # recalculate positions if this widget's size changed
        
    def setStyle(self, n: str, v: str):
        self._obj.inline_style[n] = v
        #print(self._obj.attributes)
        self._obj._apply_attrs(self._obj.attributes)
        #print(self._obj.attributes)
        self._obj.init2()
        self._obj.parent.layout_children()
        
    def bind(self, b: str, func):
        if self._obj.bindings.get(b) is None:
            self._obj.bindings[b] = []
        self._obj.bindings[b].append(func)
        
    def getElementById(self, n: str) -> "luahookobj | None":
        if self._obj.SUPPORTS_CONTAINING:
            for id, w in self._obj.idbindings.items(): # type: ignore
                if id == n:
                    return luahookobj(w)
        return None

class div(UIobject):
    SUPPORTS_CONTAINING = True
    def __init__(self, parent, style, id: str, inline_style, attrs) -> None:
        super().__init__(parent, "div", style, id, inline_style)
        self.widgets: list[UIobject] = []
        self.idbindings: dict[str, UIobject] = {}
        self.holdingw: list[None | UIobject] = [None, None, None]
        self.hoverw: UIobject | None = None
        self.bgsurf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.activew: UIobject | None = None
        #self.zindex_max = 0
        
        self._apply_attrs(attrs)
    
    def insert_widget(self, widget: UIobject):
        util._print(f"insert widget: {widget.id} into {self.id}")
        self.widgets.append(widget)
        self.idbindings[widget.id] = widget
        widget.parent = self
        
    def k_mousedown(self, pos, button):
        for w in self.widgets:
            if w.attributes["hidden"]:
                continue
            if util.in_bounds(pos, w.bbox):
                w.k_mousedown(pos, button)
                self.activew = w
                self.holdingw[button-1] = w
                return
        self.activew = None
                
    def k_mouseup(self, button):
        if self.holdingw[button-1] is not None:
            self.holdingw[button-1].k_mouseup(button)
            self.holdingw[button-1] = None
    
    def unhover(self):
        for w in self.widgets:
            w.unhover()
    
    def hover(self, pos):
        #print(f"hover {pos}, {self.id}")
        #print(self.widgets)
        for w in self.widgets:
            if w.attributes["hidden"]:
                continue
            #print(f"{w}")
            if util.in_bounds(pos, w.bbox):
                if w.SUPPORTS_CONTAINING:
                    w.hover(pos)
                if w is self.hoverw:
                    return
                else:
                    if self.hoverw is not None:
                        self.hoverw.unhover()
                    self.hoverw = w
                    w.hover(pos)
                    return
            
        if self.hoverw is not None:
            self.hoverw.unhover()
            self.hoverw = None
        
    def init2(self):
        x = 0 if self.parent is None else self.parent.x
        y = 0 if self.parent is None else self.parent.y
        self.bbox = (self.x+x,
                self.y+y,
                self.x+self.width+x, 
                self.y+self.height+y)
        #for w in self.widgets:
        #    self.zindex_max = max(self.zindex_max, w._style["_zindex"])
        
        self.widgets.sort(key=lambda wid: wid._style["_zindex"])    
        
        for w in self.widgets:
            w.init2()

    def render(self, screen):
        if self.attributes["hidden"]:
            return
        self.bgsurf.fill((0, 0, 0, 0))
        pygame.draw.rect(self.bgsurf, self._style["_bkgc"], (0, 0, self.width, self.height), border_radius=self._style["_brdr"])
        pygame.draw.rect(self.bgsurf, self._style["_brdc"], (0, 0, self.width, self.height), self._style["_brdth"], self._style["_brdr"])
        for w in self.widgets:
            w.render(self.bgsurf)
        screen.blit(self.bgsurf, (self.x, self.y))        
    
    def layout_children(self):
        util._print("layout_children")
        padding_l = self._style["_padl"]
        padding_r = self._style["_padr"]
        padding_t = self._style["_padt"]
        padding_b = self._style["_padb"]
        print(f"padding: {self._style["_pad"]}")
        for p in ["l", "r", "t", "b"]:
            print(f"padding_{p}: {self._style['_pad'+p]}")
        
        
        
        border = self._style["_brdth"]
        
        inx = self.x + padding_l + border
        iny = self.y + padding_t + border
        
        tw = 0
        th = 0
        
        if self._style.get("layout") == "vertical":
            y_offset = 0
            for child in self.widgets:
                child.x = inx
                child.y = iny + y_offset
                y_offset += child.height + padding_t
                
                tw = max(tw, child.width)
                child.calculate_pos()
                
            th = y_offset - padding_t if self.widgets else 0

        elif self._style.get("layout") == "horizontal":
            x_offset = 0
            for child in self.widgets:
                child.x = inx + x_offset
                child.y = iny
                
                x_offset += child.width + padding_l
                th = max(th, child.height)
                child.calculate_pos()
            tw = x_offset - padding_l if self.widgets else 0
        else:
            util._print(self._style.get("layout"))
            
        
        attrw = self.attributes["width"]
        attrh = self.attributes["height"]
        
        self.width = attrw if attrw > 0 else tw + (padding_l + padding_r) + (border*2)
        self.height = attrh if attrh > 0 else th + (padding_t + padding_b) + (border*2)

        x = 0 if self.parent is None else self.parent.x
        y = 0 if self.parent is None else self.parent.y

        self.bbox = (self.x+x,
                     self.y+y,
                     self.x+self.width+x, 
                     self.y+self.height+y)
        self.bgsurf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.init2()
    
    def k_keydown(self, key):
        if self.activew is not None:
            self.activew.k_keydown(key)
    
class text(UIobject):
    def __init__(self, parent, style, id: str, inline_style, attrs) -> None:
        super().__init__(parent, "text", style, id, inline_style)
        self.allowedattrs = self.allowedattrs | {
            "text": "Lorem ipsum",
            }
        self._apply_attrs(attrs)

    def init2(self):
        style = self._style
        if self.hv:
            style = self._style_hover
        if self.active:
            style = self._style_active
        
        font = pygame.font.SysFont(style["_fontf"], style["_fonts"])
        self.rendered = font.render(self.attributes["text"], True, style["_bkgc"] if self.attributes["hidden"] else style["_col"])
        #print(self.attributes["hidden"])
        self.width = self.rendered.get_width()
        self.height = self.rendered.get_height()
        self.bbox = (self.x + self.parent.x,
                     self.y + self.parent.y,
                     self.x+self.width+self.parent.x,
                     self.y+self.height+self.parent.y)
    
    def render(self, screen: pygame.Surface):
        screen.blit(self.rendered, (self.x, self.y))
        #print("render")
        
class button(UIobject):
    def __init__(self, parent, style, id: str, inline_style, attrs) -> None:
        super().__init__(parent, "button", style, id, inline_style)
        self.allowedattrs |= {"text": "Lorem ipsum"}
        
        self._apply_attrs(attrs)
        
        self.surface: pygame.Surface
    
    def k_mousedown(self, pos, button):
        if button != 1:
            return
        super().k_mousedown(pos, button)
        
    def k_mouseup(self, button):
        if button != 1:
            return
        super().k_mouseup(button)
    
    def init2(self):
        style = self._style
        if self.hv:
            style = self._style_hover
        if self.active:
            style = self._style_active
        
        font = pygame.font.SysFont(style["_fontf"], style["_fonts"])
        textr = font.render(self.attributes["text"], True, style["_col"])
        
        if self.attributes["width"] == -1:
            self.width = style["_brdth"] + textr.get_width() + style["_pad"]*2
        else:
            self.width = self.attributes["width"]
            
        if self.attributes["height"] == -1:
            self.height = style["_brdth"] + textr.get_height() + style["_pad"]*2
        else:
            self.height = self.attributes["height"]
            
        self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        pygame.draw.rect(self.surface, style["_bkgc"], (0, 0, self.width, self.height), border_radius=style["_brdr"])
        pygame.draw.rect(self.surface, style["_brdc"], (0, 0, self.width, self.height), style["_brdth"], style["_brdr"])
        #print(f"cols:\n{style}")
        
        self.surface.blit(textr, (style["_pad"], style["_pad"]))
        #print(f"padding (button): {style["_pad"]}")
        self.bbox = (self.x+self.parent.x,
                     self.y+self.parent.y,
                     self.x+self.parent.x+self.width,
                     self.y+self.parent.y+self.height)

        if self.attributes["hidden"]:
            self.surface.fill((0, 0, 0, 0))
              
    def render(self, screen):
        #print(self.bbox)
        screen.blit(self.surface, (self.x, self.y))

class img(UIobject):
    def __init__(self, parent: UIobject, style: styler, id: str, inline_style, attrs) -> None:
        super().__init__(parent, "img", style, id, inline_style)
        
        self.allowedattrs |= {"src": ""}
        self._apply_attrs(attrs)
        self.surface: pygame.Surface
    
    def init2(self):
        style = self._style
        if self.hv:
            style = self._style_hover
        if self.active:
            style = self._style_active
        
        if not os.path.exists(self.attributes["src"]):
            raise util.vl_err("Invalid path.")
        
        img = pygame.image.load(self.attributes["src"])
        if self.attributes["width"] == -1:
            self.width = img.get_width() + style["_brdth"]*2
        else:
            self.width = self.attributes["width"]
        
        if self.attributes["height"] == -1:
            self.height = img.get_height() + style["_brdth"]*2
        else:
            self.height = self.attributes["height"]
        
        img = pygame.transform.scale(img, (self.width-(style["_brdth"]*2), self.height-(style["_brdth"]*2)))
        self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.rect(self.surface, style["_brdc"], (0, 0, self.width, self.height), style["_brdth"], style["_brdr"])
        self.surface.blit(img, (style["_brdth"], style["_brdth"]))
        
        self.bbox = (self.x+self.parent.x,
                self.y+self.parent.y,
                self.x+self.parent.x+self.width,
                self.y+self.parent.y+self.height)
        
        if self.attributes["hidden"]:
            self.surface.fill((0, 0, 0, 0))
        
    def render(self, screen):
        screen.blit(self.surface, (self.x, self.y))
                
class input(UIobject):
    def __init__(self, parent: UIobject, style: styler, id: str, inline_style, attrs) -> None:
        super().__init__(parent, "input", style, id, inline_style)
        
        self.allowedattrs |= {"hint": ""}
    
        self.surface: pygame.Surface
    
    def init2(self):
        style = self._style
        if self.hv:
            style = self._style_hover
        if self.active:
            style = self._style_active
            
        font = pygame.font.SysFont(style["_fontf"], style["_fonts"])
        
        
        