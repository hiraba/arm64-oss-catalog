-- Run in SLADE's console with: script_file "roundtrip.lua".
-- Start the editor in a writable test directory containing the input PWAD.
local source = assert(Archives.OpenFile("original.wad"))
local entry = assert(source:EntryAtPath("README"))
assert(entry:Rename("EDITED"))
entry:ImportData("ARM64 edit")
assert(source:Save("saved.wad"))
Archives.Close(source)
local reopened = assert(Archives.OpenFile("saved.wad"))
assert(reopened:EntryAtPath("EDITED").size == 10)
App.LogMessage("ARM64 WAD edit/save/reopen passed")
