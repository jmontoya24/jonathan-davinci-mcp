-- Jonathan Resolve Link
-- Copyright (c) 2026 Jonathan Montoya
-- SPDX-License-Identifier: MIT
--
-- Run this from DaVinci Resolve: Workspace > Scripts > Jonathan_Resolve_Link
-- Free Resolve 21.1 and later no longer run Python menu scripts. This Lua link
-- talks to the MCP server through files in ~/.jonathan-davinci-mcp/mailbox.
-- It does not use sockets, require, or os.execute.
--
-- Leave the script running. Create ~/.jonathan-davinci-mcp/stop to shut it down.

local ALLOWED_METHODS = {
  AddMarker=true, AddFlag=true, AddColorGroup=true, AddFusionComp=true, AddItemListToMediaPool=true,
  AddRenderJob=true, AddSubFolder=true, AddTake=true, AddTrack=true, AddVersion=true, AppendToTimeline=true,
  ApplyFairlightPresetToCurrentTimeline=true, ApplyGradeFromDRX=true, ArchiveProject=true,
  AssignToColorGroup=true, AutoSyncAudio=true, ClearClipColor=true, ClearFlags=true, ClearMarkInOut=true, CloseProject=true,
  CopyGrades=true, CreateEmptyTimeline=true, CreateFusionClip=true, CreateGalleryPowerGradeAlbum=true,
  CreateGalleryStillAlbum=true, CreateMagicMask=true, CreateProject=true, CreateSubtitlesFromAudio=true,
  CreateTimelineFromClips=true, DeleteAllRenderJobs=true, DeleteClips=true, DeleteColorGroup=true,
  DeleteFolder=true, DeleteFolders=true, DeleteFusionCompByName=true, DeleteMarkerAtFrame=true,
  DeleteMarkersByColor=true, DeleteProject=true, DeleteRenderJob=true, DeleteStills=true,
  DeleteTakeByIndex=true, DeleteTimelines=true, DeleteTrack=true, DeleteVersionByName=true,
  DetectSceneCuts=true, DuplicateTimeline=true, Export=true, ExportCurrentFrameAsStill=true,
  ExportFusionComp=true, ExportLUT=true, ExportMetadata=true, ExportProject=true, ExportStills=true,
  FinalizeTake=true, Fusion=true, GetAlbumName=true, GetClipColor=true, GetClipEnabled=true, GetClipList=true,
  GetClipProperty=true, GetColorGroup=true, GetColorGroupsList=true, GetCurrentClipThumbnailImage=true,
  GetCurrentDatabase=true, GetCurrentFolder=true, GetCurrentPage=true, GetCurrentProject=true,
  GetCurrentRenderFormatAndCodec=true, GetCurrentRenderMode=true, GetCurrentStillAlbum=true,
  GetCurrentTimecode=true, GetCurrentTimeline=true, GetCurrentVersion=true, GetCurrentVideoItem=true,
  GetDatabaseList=true, GetDuration=true, GetEnd=true, GetEndFrame=true, GetFairlightPresets=true, GetFileList=true,
  GetFlagList=true, GetFolderListInCurrentFolder=true, GetFusionCompByIndex=true, GetFusionCompByName=true,
  GetFusionCompCount=true, GetFusionCompNameList=true, GetGallery=true, GetGalleryPowerGradeAlbums=true,
  GetGalleryStillAlbums=true, GetIsTrackEnabled=true, GetIsTrackLocked=true, GetItemListInTrack=true,
  GetLabel=true, GetLUT=true, GetMarkInOut=true, GetMarkerByCustomData=true, GetMarkers=true, GetMediaId=true,
  GetMediaPool=true, GetMediaPoolItem=true, GetMediaStorage=true, GetMetadata=true, GetMountedVolumeList=true, GetName=true,
  GetNodeGraph=true, GetNodeLabel=true, GetNumNodes=true, GetProductName=true,
  GetProjectListInCurrentFolder=true, GetProjectManager=true, GetProperty=true,
  GetQuickExportRenderPresets=true, GetRenderCodecs=true, GetRenderFormats=true, GetRenderJobList=true,
  GetRenderJobStatus=true, GetRenderPresetList=true, GetRootFolder=true, GetSelectedClips=true,
  GetSetting=true, GetStart=true, GetStartFrame=true, GetStartTimecode=true, GetStills=true,
  GetSubFolderList=true, GetTakeByIndex=true, GetTakesCount=true, GetTimelineByIndex=true,
  GetTimelineCount=true, GetToolsInNode=true, GetTrackCount=true, GetTrackName=true, GetTrackSubType=true,
  GetTrackTypeAndIndex=true, GetUniqueId=true, GetVersion=true, GetVersionNameList=true,
  GetVersionString=true, GetVoiceIsolationState=true, GotoParentFolder=true, GotoRootFolder=true,
  GrabAllStills=true, GrabStill=true, ImportFusionComp=true, ImportMedia=true, ImportProject=true,
  ImportStills=true, ImportTimelineFromFile=true, InsertAudioToCurrentTrackAtPlayhead=true,
  InsertFusionCompositionIntoTimeline=true, InsertFusionGeneratorIntoTimeline=true,
  InsertFusionTitleIntoTimeline=true, InsertGeneratorIntoTimeline=true, InsertOFXGeneratorIntoTimeline=true,
  InsertTitleIntoTimeline=true, IsRenderingInProgress=true, LoadFusionCompByName=true, LoadProject=true,
  LoadRenderPreset=true, LoadVersionByName=true, MoveClips=true, MoveFolders=true, OpenFolder=true,
  OpenPage=true, RefreshLUTList=true, RelinkClips=true, RemoveFromColorGroup=true, RenameFusionCompByName=true,
  RenameVersionByName=true, RenderWithQuickExport=true, ReplaceClip=true, ResetAllGrades=true,
  RestoreProject=true, SaveProject=true, SelectTakeByIndex=true, SetAlbumName=true, SetCDL=true,
  SetClipColor=true, SetClipEnabled=true, SetClipProperty=true, SetClipsLinked=true, SetCurrentDatabase=true,
  SetCurrentFolder=true, SetCurrentRenderFormatAndCodec=true, SetCurrentRenderMode=true,
  SetCurrentStillAlbum=true, SetCurrentTimecode=true, SetCurrentTimeline=true, SetLabel=true, SetLUT=true,
  SetMarkInOut=true, SetMetadata=true, SetName=true, SetNodeEnabled=true, SetProperty=true,
  SetRenderSettings=true, SetSetting=true, SetStartTimecode=true, SetTrackEnable=true, SetTrackLock=true,
  SetTrackName=true, SetVoiceIsolationState=true, SmartReframe=true, Stabilize=true, StartRendering=true,
  StopRendering=true, UnlinkClips=true, UpdateMarkerCustomData=true
}

local ALLOWED_CONSTANTS = {
  EXPORT_AAF=true, EXPORT_AAF_EXISTING=true, EXPORT_AAF_NEW=true, EXPORT_ALE=true, EXPORT_ALE_CDL=true,
  EXPORT_CDL=true, EXPORT_DOLBY_VISION_VER_2_9=true, EXPORT_DOLBY_VISION_VER_4_0=true,
  EXPORT_DOLBY_VISION_VER_5_1=true, EXPORT_DRT=true, EXPORT_EDL=true, EXPORT_FCPXML_1_10=true,
  EXPORT_FCPXML_1_8=true, EXPORT_FCPXML_1_9=true, EXPORT_FCP_7_XML=true, EXPORT_HDR_10_PROFILE_A=true,
  EXPORT_HDR_10_PROFILE_B=true, EXPORT_LUT_17PTCUBE=true, EXPORT_LUT_33PTCUBE=true,
  EXPORT_LUT_65PTCUBE=true, EXPORT_LUT_PANASONICVLUT=true, EXPORT_MISSING_CLIPS=true, EXPORT_NONE=true,
  EXPORT_OTIO=true, EXPORT_SDL=true, EXPORT_TEXT_CSV=true, EXPORT_TEXT_TAB=true,
  AUDIO_SYNC_MODE=true, AUDIO_SYNC_CHANNEL_NUMBER=true, AUDIO_SYNC_RETAIN_EMBEDDED_AUDIO=true,
  AUDIO_SYNC_RETAIN_VIDEO_METADATA=true, AUDIO_SYNC_WAVEFORM=true, AUDIO_SYNC_TIMECODE=true,
  AUDIO_SYNC_CHANNEL_AUTOMATIC=true, AUDIO_SYNC_CHANNEL_MIX=true,
  SUBTITLE_LANGUAGE=true, SUBTITLE_CAPTION_PRESET=true, SUBTITLE_CHARS_PER_LINE=true,
  SUBTITLE_LINE_BREAK=true, SUBTITLE_GAP=true, AUTO_CAPTION_AUTO=true, AUTO_CAPTION_ENGLISH=true
}

local unpack_args = unpack or table.unpack

local function home_dir()
  return os.getenv("JDM_HOME") or os.getenv("HOME") or os.getenv("USERPROFILE") or "."
end

local function state_dir()
  return home_dir() .. "/.jonathan-davinci-mcp"
end

local function join(a, b)
  return a .. "/" .. b
end

local function read_file(path)
  if fu ~= nil and fu.OpenFile ~= nil then
    local handle = fu:OpenFile(path, 1)
    if handle ~= nil then
      local parts = {}
      while true do
        local line = handle:ReadLine()
        if line == nil then break end
        parts[#parts + 1] = line
      end
      if handle.Close ~= nil then handle:Close() end
      return table.concat(parts)
    end
  end
  if io ~= nil and io.open ~= nil then
    local handle = io.open(path, "r")
    if handle == nil then return nil end
    local data = handle:read("*a")
    handle:close()
    return data
  end
  return nil
end

local function write_file(path, text)
  if fu ~= nil and fu.OpenFile ~= nil then
    local handle = fu:OpenFile(path, 2)
    if handle ~= nil then
      handle:WriteLine(text)
      if handle.Close ~= nil then handle:Close() end
      return true
    end
  end
  if io ~= nil and io.open ~= nil then
    local handle = io.open(path, "w")
    if handle == nil then return false end
    handle:write(text)
    handle:close()
    return true
  end
  return false
end

local function file_exists(path)
  local data = read_file(path)
  return data ~= nil
end

local function wait_a_bit()
  if bmd ~= nil and bmd.wait ~= nil then
    bmd.wait(0.05)
    return
  end
  local start = os.clock()
  while os.clock() - start < 0.05 do end
end

-- Minimal JSON codec for the link protocol.
local function json_escape(text)
  text = string.gsub(text, "\\", "\\\\")
  text = string.gsub(text, "\"", "\\\"")
  text = string.gsub(text, "\n", "\\n")
  text = string.gsub(text, "\r", "\\r")
  text = string.gsub(text, "\t", "\\t")
  return text
end

local function is_array(value)
  local count = 0
  for key, _ in pairs(value) do
    if type(key) ~= "number" then return false end
    count = count + 1
  end
  if count == 0 then return false end
  for index = 1, count do
    if value[index] == nil then return false end
  end
  return true
end

local encode_value

local function encode_table(value)
  if is_array(value) then
    local parts = {}
    for index = 1, #value do
      parts[index] = encode_value(value[index])
    end
    return "[" .. table.concat(parts, ",") .. "]"
  end
  local parts = {}
  for key, item in pairs(value) do
    parts[#parts + 1] = "\"" .. json_escape(tostring(key)) .. "\":" .. encode_value(item)
  end
  return "{" .. table.concat(parts, ",") .. "}"
end

encode_value = function(value)
  local kind = type(value)
  if value == nil then return "null" end
  if kind == "boolean" then return value and "true" or "false" end
  if kind == "number" then return tostring(value) end
  if kind == "string" then return "\"" .. json_escape(value) .. "\"" end
  if kind == "table" then return encode_table(value) end
  return "null"
end

local function skip_ws(text, index)
  while true do
    local char = string.sub(text, index, index)
    if char == " " or char == "\n" or char == "\r" or char == "\t" then
      index = index + 1
    else
      return index
    end
  end
end

local parse_value

local function parse_string(text, index)
  index = index + 1
  local parts = {}
  while index <= #text do
    local char = string.sub(text, index, index)
    if char == "\"" then
      return table.concat(parts), index + 1
    elseif char == "\\" then
      local nxt = string.sub(text, index + 1, index + 1)
      local map = {n="\n", r="\r", t="\t", ["\\"]="\\", ["\""]="\"", ["/"]="/"}
      parts[#parts + 1] = map[nxt] or nxt
      index = index + 2
    else
      parts[#parts + 1] = char
      index = index + 1
    end
  end
  error("Unterminated JSON string")
end

local function parse_number(text, index)
  local start = index
  if string.sub(text, index, index) == "-" then index = index + 1 end
  while string.match(string.sub(text, index, index), "%d") do index = index + 1 end
  if string.sub(text, index, index) == "." then
    index = index + 1
    while string.match(string.sub(text, index, index), "%d") do index = index + 1 end
  end
  local raw = string.sub(text, start, index - 1)
  return tonumber(raw), index
end

local function parse_array(text, index)
  index = skip_ws(text, index + 1)
  local result = {}
  if string.sub(text, index, index) == "]" then return result, index + 1 end
  while true do
    local value
    value, index = parse_value(text, index)
    result[#result + 1] = value
    index = skip_ws(text, index)
    local char = string.sub(text, index, index)
    if char == "]" then return result, index + 1 end
    if char ~= "," then error("Expected comma in JSON array") end
    index = skip_ws(text, index + 1)
  end
end

local function parse_object(text, index)
  index = skip_ws(text, index + 1)
  local result = {}
  if string.sub(text, index, index) == "}" then return result, index + 1 end
  while true do
    if string.sub(text, index, index) ~= "\"" then error("Expected JSON object key") end
    local key
    key, index = parse_string(text, index)
    index = skip_ws(text, index)
    if string.sub(text, index, index) ~= ":" then error("Expected colon in JSON object") end
    index = skip_ws(text, index + 1)
    local value
    value, index = parse_value(text, index)
    result[key] = value
    index = skip_ws(text, index)
    local char = string.sub(text, index, index)
    if char == "}" then return result, index + 1 end
    if char ~= "," then error("Expected comma in JSON object") end
    index = skip_ws(text, index + 1)
  end
end

parse_value = function(text, index)
  index = skip_ws(text, index)
  local char = string.sub(text, index, index)
  if char == "\"" then return parse_string(text, index) end
  if char == "{" then return parse_object(text, index) end
  if char == "[" then return parse_array(text, index) end
  if char == "-" or string.match(char, "%d") then return parse_number(text, index) end
  if string.sub(text, index, index + 3) == "true" then return true, index + 4 end
  if string.sub(text, index, index + 4) == "false" then return false, index + 5 end
  if string.sub(text, index, index + 3) == "null" then return nil, index + 4 end
  error("Invalid JSON at position " .. tostring(index))
end

local function json_decode(text)
  local value = parse_value(text, 1)
  return value
end

local handles = { resolve = resolve }
local next_handle = 1

local function store_handle(obj)
  local handle = "h" .. tostring(next_handle)
  next_handle = next_handle + 1
  handles[handle] = obj
  return handle
end

local function is_resolve_object(value)
  local kind = type(value)
  if kind == "userdata" then return true end
  if kind == "table" and type(value.GetName) == "function" then return true end
  return false
end

local encode_result

encode_result = function(value)
  if value == nil or type(value) == "boolean" or type(value) == "number" or type(value) == "string" then
    return value
  end
  if is_resolve_object(value) then
    return { ["$handle"] = store_handle(value), ["$kind"] = type(value) }
  end
  if type(value) == "table" then
    if is_array(value) then
      local result = {}
      for index = 1, #value do
        result[index] = encode_result(value[index])
      end
      return result
    end
    local result = {}
    for key, item in pairs(value) do
      result[key] = encode_result(item)
    end
    return result
  end
  return tostring(value)
end

local function decode_args(value)
  if type(value) ~= "table" then return value end
  if value["$handle"] ~= nil then
    local obj = handles[value["$handle"]]
    if obj == nil then error("Unknown Resolve handle: " .. tostring(value["$handle"])) end
    return obj
  end
  if is_array(value) then
    local result = {}
    for index = 1, #value do
      result[index] = decode_args(value[index])
    end
    return result
  end
  local result = {}
  for key, item in pairs(value) do
    result[key] = decode_args(item)
  end
  return result
end

local function dispatch(payload)
  local kind = payload.kind
  if kind == "ping" then
    local info = { ok = true, mode = "mailbox" }
    if resolve ~= nil then
      local ok_product, product = pcall(function() return resolve:GetProductName() end)
      local ok_version, version = pcall(function() return resolve:GetVersionString() end)
      if ok_product then info.product = product end
      if ok_version then info.version = version end
    end
    return info
  end
  local handle = payload.handle or "resolve"
  local target = handles[handle]
  if target == nil then error("Unknown Resolve handle: " .. tostring(handle)) end
  if kind == "attr" then
    local name = payload.name
    if not ALLOWED_CONSTANTS[name] then error("Constant is not allowed: " .. tostring(name)) end
    return encode_result(target[name])
  end
  if kind == "call" then
    local method = payload.method
    if not ALLOWED_METHODS[method] then error("Method is not allowed: " .. tostring(method)) end
    local args = decode_args(payload.args or {})
    local fn = target[method]
    if fn == nil then error("Resolve object has no method " .. tostring(method)) end
    local result = fn(target, unpack_args(args))
    return encode_result(result)
  end
  error("Unknown request kind")
end

local function write_session()
  local record = {
    mode = "mailbox",
    updated = os.time(),
    product = "DaVinci Resolve"
  }
  write_file(join(state_dir(), "session.json"), encode_value(record))
end

local function main()
  if resolve == nil then
    return
  end
  handles.resolve = resolve
  local token_text = read_file(join(state_dir(), "link.token"))
  if token_text == nil then
    return
  end
  local token = string.gsub(token_text, "%s+", "")
  local mailbox = join(state_dir(), "mailbox")
  local request_path = join(mailbox, "request.json")
  local response_path = join(mailbox, "response.json")
  local last_id = nil
  write_session()
  while true do
    if file_exists(join(state_dir(), "stop")) then
      write_file(join(state_dir(), "session.json"), "")
      return
    end
    write_session()
    local raw = read_file(request_path)
    if raw ~= nil and raw ~= "" then
      local ok_parse, payload = pcall(json_decode, raw)
      if ok_parse and type(payload) == "table" and payload.id ~= nil and payload.id ~= last_id then
        last_id = payload.id
        local response
        if payload.token ~= token then
          response = { id = payload.id, ok = false, error = "Bad link token" }
        else
          local ok_call, result = pcall(dispatch, payload)
          if ok_call then
            response = { id = payload.id, ok = true, result = result }
          else
            response = { id = payload.id, ok = false, error = tostring(result) }
          end
        end
        write_file(response_path, encode_value(response))
      end
    end
    wait_a_bit()
  end
end

main()
