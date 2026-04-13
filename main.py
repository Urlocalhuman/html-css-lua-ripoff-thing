import os
import pygame
import sys
import util
import objects
import getostheme
from hashlib import sha512
from random import randint
from lupa import lua51

os.system("clear")

class header:
    def __init__(self, content: str) -> None:
        util.section = "<header>"
        
        self.title: str
        self.geometry: tuple
        self.framerate: int
        self.resizable: bool
        self.script: list
        
        self.attrb = {
            "title": "Window",
            "geometry": "0x0",
            "framerate": 60,
            "resizable": False,
            "script": "",
        }
        
        lst = []
        def scr_process(script: str):
            if not script:
                return []
            script = script.strip()
            if not os.path.isfile(script):
                util.vl_err("Invalid path")
            lst.append(script)
            return lst
            
        
        self.update_rules = {
            "title": None, # will just pass through
            "geometry": util.gparse,
            "framerate": int,
            "resizable": util.tobool,
            "script": scr_process,
        }
        
        self._content = content
        self.parse()
        
    def parse(self):
        for ln in self._content.split("\n"):
            
            ln = ln.strip()
            if ln == "<header>" or not ln or ln.startswith("//"):
                util.line += 1
                continue
            
            ln = ln.split()

            if ln[0].startswith("."):
                if ln[0][1:] in self.attrb.keys():
                    self.attrb[ln[0][1:]] = util.merges(*ln[1:], sep=" ")
                else:
                    util.vl_err(f"No attribute named \"{ln[0]}\".")
            else:
                util.vl_err(f"Unknown statement: {util.merges(*ln)}")
                
            util.line += 1
        self.update()
                      
    def update(self):
        for attribute, value in self.attrb.items():
            if self.update_rules.get(attribute) is None:
                setattr(self, attribute, value)
            else:
                setattr(self, attribute, self.update_rules[attribute](value))
                #print("set", attribute, "to", self.update_rules[attribute](value))
    
class styler:
    def __init__(self, content: str) -> None:
        util.section = "<styler>"
        
        self.classes: dict[str, dict] = {}
        self.customclasses: dict[str, dict] = {}
        self.idclasses: dict[str, dict] = {}
        
        body = util.class_generic("body")
        
        #sys_th = getostheme.isDarkMode()
        
        body["body"]["color"] = "black" #"#242424" if sys_th else "#f1f1f1"
        body["body"]["background-color"] = "white" #"white" if sys_th else "black"
        body["body"]["font-family"] = "Ubuntu"
        body["body"]["font-size"] = "normal"
        body["body"]["border-color"] = "black"
        body["body"]["border-thickness"] = "0px"
        body["body"]["border-radius"] = "0px"
        body["body"]["padding"] = "0px"
        
        self.classes.update(body)
        self.classes.update(util.class_generic("text"))
        self.classes.update(util.class_generic("div"))
        self.classes.update(util.class_button())
        self.classes.update(util.class_generic("img"))
        
        #print(self.classes)
        self._content = content
        
        self.internalattrs = {
            "color": "_col",
            "background-color": "_bkgc",
            "font-family": "_fontf",
            "font-size": "_fonts",
            "layout": "_none",
            "border-color": "_brdc",
            "border-thickness": "_brdth",
            "border-radius": "_brdr",
            "padding": "_pad",
            "padding-top": "_padt",
            "padding-bottom": "_padb",
            "padding-left": "_padl",
            "padding-right": "_padr",
            "position": "_pos",
            "x": "_x",
            "y": "_y",
            "z-index": "_zindex"
        }
        
        def _none(value):
            return value
        
        self.convert_internal = {
            "_none": _none,
            
            "_col": util.to_rgba,
            "_bkgc": util.to_rgba,
            "_fontf": _none,
            "_fonts": util.to_size,
            
            "_brdc": util.to_rgba,
            "_brdth": util.to_size,
            "_brdr": util.to_size,
            "_pad": util.to_size,
            "_padt": util.to_size,
            "_padb": util.to_size,
            "_padl": util.to_size,
            "_padr": util.to_size,
            "_pos": _none,
            "_x": util.to_size,
            "_y": util.to_size,
            "_zindex": int,
        }
        
        self.parse()
        
    def parse(self):
        currently_styling = self.classes["body"]
        
        for ln in self._content.split("\n"):
            ln = ln.strip()
            if ln == "<styler>" or not ln or ln.startswith("//"):
                util.line += 1
                continue
            
            ln = ln.split()
            
            if ln[0][0] in ("#", ">", "$"):
                if ln[0][0] == "#":
                    if self.classes.get(ln[0][1:]) is None:
                        util.vl_err("Not a class.")
                    currently_styling = self.classes.get(ln[0][1:])
                elif ln[0][0] == ">":
                    if self.customclasses.get(ln[0][1:]) is None:
                        self.customclasses[ln[0][1:]] = {}
                    currently_styling = self.customclasses.get(ln[0][1:])
                else:
                    if self.idclasses.get(ln[0][1:]) is None:
                        self.idclasses[ln[0][1:]] = {}
                    currently_styling = self.idclasses.get(ln[0][1:])

            
            elif ln[0][0] == ".":
                attrname = ln[0][1:]
                attrvalue = util.merges(*ln[1:], sep=" ")
                
                if attrname in self.internalattrs.keys():
                    #internal_n = self.internalattrs[attrname]
                    #internal_f = self.convert_internal[internal_n]
                    
                    currently_styling[attrname] = attrvalue # type: ignore
                    print(f"set {currently_styling} {attrname} to {attrvalue}")
                    #currently_styling[internal_n] = internal_f(attrvalue) # type: ignore
                else:
                    util.vl_err(f"Invalid attribute: {attrname}.")
            else:
                util.vl_err(f"Unknown statement: {util.merges(*ln)}")
            
            util.line += 1
            
    def check_inherits(self, cls: dict, cls_n: str, tree: dict):
        #dc = 0
        for k, v in cls.items():
            if isinstance(v, str) and v.startswith("inherit"):
                if v.startswith("inherit-"):
                    #dc += 1
                    ifrom = v[8:]
                    cls[k] = cls[ifrom]
                    print(f"{cls[k]} ({k}) -> {cls[ifrom]} ({ifrom})")
                else:
                    c_index = cls_n.find(":")
                    if c_index < 0:
                        cls[k] = self.classes["body"][k]
                    else:
                        cls[k] = tree[cls_n[:c_index]][k]
        #if dc:
        #    self.check_inherits(cls, cls_n, tree)
                    
    def update_internal_values(self):
        util.section = "<styler>"
        for cls_t in [self.classes, self.customclasses, self.idclasses]:
            for sn, sub in cls_t.items():
                self.check_inherits(sub, sn, cls_t)
                for attr, value in list(sub.items()): # use a list or it'll cause an error
                    if not attr.startswith("_"):
                        i_n = self.internalattrs[attr]
                        i_f = self.convert_internal[i_n]
                        sub[i_n] = i_f(value) # its this line, since it adds a value to a dict while its iterating
                        print(f"update {sn}.{attr}: {value} -> {i_f(value)}")
        util.section = "<design>"
                        
    def process_style(self, stl: dict):
        for attr, value in list(stl.items()):
            if not attr.startswith("_"):
                i_n = self.internalattrs[attr]
                i_f = self.convert_internal[i_n]
                stl[i_n] = i_f(value)          
                    
class design:
    def __init__(self, content: str, style: styler) -> None:
        util.section = "<design>"
        self.styler = style
        self.widgets: list[objects.UIobject] = []
        self.idbindings: dict[str, objects.UIobject] = {}
        self.widbindings = {
            "text": objects.text,
            "button": objects.button,
            "div": objects.div,
            "img": objects.img,
        }
        
        self.body = objects.div(None, style, "body", {}, {})
        
        
        hdr = content.find("<design>") + len("<design>")
        self.content = content[hdr:].strip()
        
        style.update_internal_values()
        self.parse(self.body, self.content)
        self.body.init2()
        #for w in self.widgets:
        #    w.init2()
        for w in self.widgets:
            w.layout_children()
        self.body.layout_children()
        #self.body.layout_children()


        
    def create_widget(self, parent, wid: str, content: str):
        #print(f"Creating {wid} widget")
        call: objects.UIobject | None = self.widbindings.get(wid)
        if call is None:
            raise util.vl_err("Not a valid UIobject")

        attrs = {}
        style = {}
        id = sha512(f"OBJ{randint(-1000, 1000)}ID{randint(-1000, 1000)}".encode()).hexdigest()
        newobj = None

        for ln in content.strip().split("\n"):
            ln = ln.strip()
            if not ln or ln.startswith("//"):
                continue
            ln = ln.split()
            if ln[0].startswith(";"):
                if ln[0][1:] == "id":
                    id = util.merges(*ln[1:])
                else:
                    attrs[ln[0][1:]] = util.merges(*ln[1:], sep=" ")
            elif ln[0].startswith("."):
                style[ln[0][1:]] = util.merges(*ln[1:])
            else:
                newobj = call(None, self.styler, id, style, attrs) # assume it's finished with styling and attributes
                if not newobj.SUPPORTS_CONTAINING:
                    util.vl_err(f"Unknown statement/attribute/style: {util.merges(*ln)}")
                
                self.parse(newobj, content[content.find(util.merges(*ln, sep=" ")):])
                break
                
        if newobj is None:
            newobj = call(None, self.styler, id, style, attrs)
        self.idbindings[id] = newobj
        if parent is self.body:
            self.widgets.append(newobj)
        self.body.idbindings[id] = newobj
        parent.insert_widget(newobj)
        
        print(f"Created {wid} object:")
        print(f"ID {id}")
        print(f"Attributes: {attrs}")
        print(f"Style: {style}")
 
    def parse(self, parent, txt: str):
        depth = 0
        
        widgets_i: list[list[int]] = []
        widgets: list[list[str]] = []
        wn = -1
        
        for i in range(len(txt)):
            if txt[i] == "{":
                depth += 1
                
                if depth == 1:
                    widgets_i.append([i+1])
                    wn += 1
                    
            elif txt[i] == "}" and depth > 0:
                depth -= 1
                
                if depth == 0:
                    widgets_i[wn].append(i)                

        
        prev = 0
        for w in widgets_i:
            widgets.append([
                txt[prev:w[0]-1].strip(),
                txt[w[0]:w[1]].strip()
                ])
            prev = w[1]+1

        for w2 in widgets:
            self.create_widget(parent, w2[0], w2[1])  
    
    def render(self, screen):
        for w in self.widgets:
            w.render(screen)
    
class file:
    def __init__(self, content: str) -> None:
        clen = len(content)
        
        hloc = content.find("<header>")
        sloc = content.find("<styler>")
        dloc = content.find("<design>")
        
        locs = sorted([hloc, sloc, dloc])

        hdr = locs.index(hloc)
        #print("0hdr:", hdr)
        if hdr+1 == 3:
            nextp = clen
        else:
            nextp = locs[hdr+1]
        #print("0nextp:", nextp)
        hdr = content[locs[hdr]:nextp]
        #print("1hdr:", hdr)
        
        stl = locs.index(sloc)
        if stl+1 == 3:
            nextp = clen
        else:
            nextp = locs[stl+1]
        stl = content[locs[stl]:nextp]

        dsn = locs.index(dloc)
        if dsn+1 == 3:
            nextp = clen
        else:
            nextp = locs[locs[dsn]+1]
        dsn = content[dsn:nextp]
        
        
        self.header = header(hdr)
        self.styler = styler(stl)
        self.design = design(dsn, self.styler)

class script:
    def __init__(self, file) -> None:
        with open(file, "r") as f:
            src = f.read()
        self.lua = lua51.LuaRuntime(unpack_returned_tuples=True)
        self.globals = self.lua.globals()
        self.src = src
        self.file = file
        
        for name in ["os", "io", "debug", "package"]:
            del self.globals[name]

        ng = self.lua.table()
        allowed = [
            "assert", "error", "ipairs", "pairs",
            "next", "select", "tonumber", "tostring", "type",
            "math", "string", "table"
        ]
        for name in allowed:
            ng[name] = self.globals[name]
        ng["print"] = self._lprint
        
        
        self.globals = ng

    def _lprint(self, *args, **kwargs):
        util.print_yellow(f"[LUA@{self.file}]", *args, **kwargs)
        
    def exec(self):
        #print(f"load {self.src}")
        try:
            sandbox = self.lua.eval("""
                    function(env, code)
                        local f, err = loadstring(code);
                        if not f then error(err) end
                        setfenv(f, env);
                        return f() 
                    end""")

            sandbox(self.globals, self.src) #type: ignore
        except Exception as e:
            util.lua_err(e, self._lprint)
            
class app:
    def __init__(self, f: str) -> None:
        pygame.init()
        self.window: pygame.Surface
        self.content: file
        self.scripts: list[script] = []
        self.read(f)
        
    def read(self, f: str):
        with open(f, "r") as fl:
            self.content = file(fl.read())
        return
    
    def run(self):
        util.section = "<main>"
        #self.content.header.parse()
        
        hdr = self.content.header
        stl = self.content.styler
        dsn = self.content.design
        
        dsn.body.width, dsn.body.height = hdr.geometry
        
        runtime = 0
        updatetime = 0

        for scr in hdr.script:
            s = script(scr)
            self.scripts.append(s)

        
        self.window = pygame.display.set_mode(hdr.geometry, pygame.SRCALPHA | (pygame.RESIZABLE if hdr.resizable else 0))
        pygame.display.set_caption(hdr.title)
        self.clock = pygame.time.Clock()
        
        running = True
        self.document = objects.luahookobj(dsn.body)
        util.stage = 1
        print(f"\n{'-'*8}CONSOLE{'-'*8}\n")
        for s in self.scripts:
            s.globals["document"] = self.document
            s.exec()
        f = pygame.font.Font(None, 24)
        
        while running:
            #print(stl.classes)
            self.window.fill(stl.classes["body"]["_bkgc"])
            pos = pygame.mouse.get_pos()
            dsn.body.hover(pos)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    return
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button < 4:
                        dsn.body.k_mousedown(event.pos, event.button)
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button < 4:
                        dsn.body.k_mouseup(event.button)
                elif event.type == pygame.KEYDOWN:
                    dsn.body.k_keydown(event.key)
                    
                
            dsn.render(self.window)
            #self.window.blit(f.render(f"{pos[0]}, {pos[1]}", True, (0, 0, 0, 255)), pos)
            dt = self.clock.tick(hdr.framerate)
            runtime += dt
            pygame.display.flip()
                
            
            
            
        
    
    
if __name__ == "__main__":
    a = app(sys.argv[2] if len(sys.argv) > 1 else "template")
    a.run()
    os.system("clear")
    sys.exit()
    