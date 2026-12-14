-- The parts of the game's own Lua library that every campaign mod uses, for tests outside the game.
-- They behave like the game's script/_lib/lib_core.lua and lib_common.lua (data_script.pack, read
-- 2026-12-14). Each mod's tests/mock_game.lua adds the characters, panels and so on that it needs,
-- and must define core:get_ui_root(). Its UI components are tables with an `id` and `kids`.

core = {}

local listeners = {}

function core:add_listener(name, event, condition, callback, persistent)
    assert(condition == true or type(condition) == "function", "condition must be a function or true")
    table.insert(listeners, {
        name = name, event = event, condition = condition, callback = callback, persistent = persistent,
    })
end

function core:remove_listener(name)
    for i = #listeners, 1, -1 do
        if listeners[i].name == name then
            table.remove(listeners, i)
        end
    end
end

-- What the game does on an event: check every condition first, drop the matching listeners that aren't
-- persistent, then run the callbacks in the order they were added.
function fire(event, context)
    local to_call, kept = {}, {}
    for _, l in ipairs(listeners) do
        local matches = l.event == event and (l.condition == true or l.condition(context))
        if matches then
            table.insert(to_call, l.callback)
        end
        if l.persistent or not matches then
            table.insert(kept, l)
        end
    end
    listeners = kept
    for _, callback in ipairs(to_call) do
        callback(context)
    end
end

-- A campaign is loaded again: the Lua state is new, so no listener survives.
function forget_listeners()
    listeners = {}
end

-- Each name is searched for among all descendants of the one before. Returns false if one is missing,
-- or if the first argument is nil or false. With only names, the search starts at the UI root.
-- Assumed: which one Find picks when several match (it's engine code). Here the first, depth first.
local function find_descendant(component, id)
    for _, kid in ipairs(component.kids) do
        local found = kid.id == id and kid or find_descendant(kid, id)
        if found then
            return found
        end
    end
    return false
end

function find_uicomponent(...)
    local path = { ... }
    local component, first = path[1], 2
    if type(component) == "string" then
        component, first = core:get_ui_root(), 1
    end
    for i = first, select("#", ...) do
        component = component and find_descendant(component, path[i])
    end
    return component or false
end

-- The UI side asks, the model side answers through the UITrigger event. In the game that takes a
-- moment (it goes through the multiplayer queue); here it happens at once.
CampaignUI = {}
function CampaignUI.TriggerCampaignScriptEvent(faction_cqi, text)
    fire("UITrigger", {
        trigger = function() return text end,
        faction_cqi = function() return faction_cqi end,
    })
end
