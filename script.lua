print("Hello from lua!")
text = document:getElementById("textitem1")
--text:setattr("hidden", "1")
text:setStyle("color", "green")
button = document:getElementById("button1")
clicks = 0
b2 = document:getElementById("button2")

button:bind("onclick", function ()
    print("Button click")
    clicks = clicks + 1
    button:setAttr("text", "Button clicked "..clicks.." times!")
end)

b2:bind("onclick", function ()
    print("B2 Click")
end)

--[[prc = 10

document:getElementById("img-python"):bind("onclick", function ()
    document:getElementById("img-python"):setAttr("width", ""..prc.."%")
    document:getElementById("img-python"):setAttr("height", ""..prc.."%")
    prc = prc + 5
end)
]]