-- Copyright © 2017–2022 Albert Krewinkel, Robert Winkler,
--+          © 2023–2026 Albert Krewinkel, Egon Willighagen, Adriano Rutz
--
-- This library is free software; you can redistribute it and/or modify it
-- under the terms of the MIT license.

local _version = '1.2.1'
local properties_and_aliases = {
  agreesWith = {
    'agreeWith',
    'agree_with',
    'agrees_with',
  },
  citation = {
  },
  cites = {
  },
  citesAsAuthority = {
    'asAuthority',
    'cites_as_authority',
    'as_authority',
    'authority'
  },
  citesAsDataSource = {
    'asDataSource',
    'dataSource',
    'cites_as_data_source',
    'as_data_source',
    'data_source'
  },
  citesAsEvidence = {
    'asEvidence',
    'cites_as_evidence',
    'as_evidence',
    'evidence'
  },
  citesAsMetadataDocument = {
    'asMetadataDocument',
    'metadataDocument',
    'cites_as_metadata_document',
    'as_metadata_document',
    'metadata_document',
    'metadata'
  },
  citesAsPotentialSolution = {
    'cites_as_potential_solution',
    'potentialSolution',
    'potential_solution',
    'solution'
  },
  citesAsRecommendedReading = {
    'asRecommendedReading',
    'recommendedReading',
    'cites_as_recommended_reading',
    'as_recommended_reading',
    'recommended_reading'
  },
  citesAsRelated = {
    'cites_as_related',
    'related',
  },
  citesAsSourceDocument = {
    'cites_as_source_document',
    'sourceDocument',
    'source_document'
  },
  citesForInformation = {
    'cites_for_information',
    'information',
  },
  compiles = {
  },
  confirms = {
  },
  containsAssertionFrom = {
    'contains_assertion_from',
  },
  corrects = {
  },
  credits = {
  },
  critiques = {
  },
  derides = {
  },
  describes = {
  },
  disagreesWith = {
    'disagrees_with',
    'disagree',
    'disagrees'
  },
  discusses = {
  },
  disputes = {
  },
  documents = {
  },
  extends = {
  },
  includesExcerptFrom = {
    'excerptFrom',
    'excerpt',
    'excerpt_from',
    'includes_excerpt_from',
  },
  includesQuotationFrom = {
    'quotationFrom',
    'includes_quotation_from',
    'quotation',
    'quotation_from'
  },
  linksTo = {
    'links_to',
    'link'
  },
  obtainsBackgroundFrom = {
    'backgroundFrom',
    'obtains_background_from',
    'background',
    'background_from'
  },
  providesDataFor = {
    'provides_data_for',
  },
  obtainsSupportFrom = {
    'obtains_support_from',
  },
  qualifies = {
  },
  parodies = {
  },
  refutes = {
  },
  repliesTo = {
    'replies_to',
  },
  retracts = {
  },
  reviews = {
  },
  ridicules = {
  },
  speculatesOn = {
    'speculates_on',
  },
  supports = {
  },
  updates = {
  },
  usesConclusionsFrom = {
    'uses_conclusions_from'
  },
  usesDataFrom = {
    'dataFrom',
    'uses_data_from',
    'data',
    'data_from'
  },
  usesMethodIn = {
    'methodIn',
    'uses_method_in',
    'method',
    'method_in'
  },
}

local default_cito_property = 'cites'

local properties_by_alias = {}
for property, aliases in pairs(properties_and_aliases) do
  properties_by_alias[property] = property
  for _, alias in pairs(aliases) do
    properties_by_alias[alias] = property
  end
end

local function is_crossref (id)
  return id:match('^fig%-') or id:match('^tbl%-') or id:match('^sec%-') or id:match('^eq%-')
end

local function split_cito_from_id (citation_id)
  local clean_id = citation_id:gsub('^cito[:_]', '')
  local cito_props = {}
  local rest = clean_id

  while true do
    local prop_alias, remainder = rest:match('^([^:]+):(.+)$')
    if prop_alias and properties_by_alias[prop_alias] then
      table.insert(cito_props, properties_by_alias[prop_alias])
      rest = remainder
    else
      break
    end
  end

  if #cito_props == 0 then
    table.insert(cito_props, default_cito_property)
  end

  return cito_props, rest
end

local function store_cito (cito_cites, cito_edges, prop, cite_id)
  if not prop or is_crossref(cite_id) then
    return
  end
  if not cito_cites[prop] then
    cito_cites[prop] = {}
  end
  table.insert(cito_cites[prop], cite_id)
  table.insert(cito_edges, {key = cite_id, prop = prop})
end

local function extract_cito (cito_cites, cito_edges)
  return function (cite)
    local deduped = pandoc.List()
    local seen_in_group = {}
    for _, citation in pairs(cite.citations) do
      local orig_id = citation.id
      if is_crossref(orig_id) then
        deduped:insert(citation)
      else
        local cito_props, cite_id = split_cito_from_id(orig_id)
        for _, cito_prop in ipairs(cito_props) do
          store_cito(cito_cites, cito_edges, cito_prop, cite_id)
        end
        cite.content = cite.content:walk {
          Str = function (str)
            return str.text:gsub(orig_id, cite_id)
          end
        }
        citation.id = cite_id
        if not seen_in_group[cite_id] then
          seen_in_group[cite_id] = true
          deduped:insert(citation)
        end
      end
    end
    cite.citations = deduped
    return cite
  end
end

local function format_comma(val)
  local s = tostring(math.floor(tonumber(val) or 0))
  local k
  while true do
    s, k = s:gsub("^(-?%d+)(%d%d%d)", "%1,%2")
    if k == 0 then break end
  end
  return s
end

local function load_numbers()
  local f = io.open('data/processed/numbers.json', 'r')
  if not f then return nil end
  local raw = f:read('*a')
  f:close()
  local ok, decoded = pcall(pandoc.json.decode, raw)
  if ok then return decoded end
  return nil
end

local function resolve_meta_python(payload)
  return function(code)
    if not payload then return nil end
    local txt = code.text
    local expr = txt:match('^%{python%}%s*(.+)$')
    if not expr then return nil end
    local fmt_tbl, fmt_key = expr:match("^fmt%(%s*([ngs])%[['\"]([^'\"]+)['\"]%]%s*%)$")
    if fmt_tbl and fmt_key and payload[fmt_tbl] and payload[fmt_tbl][fmt_key] ~= nil then
      return pandoc.Str(format_comma(payload[fmt_tbl][fmt_key]))
    end
    local tbl, key = expr:match("^([ngs])%[['\"]([^'\"]+)['\"]%]$")
    if tbl and key and payload[tbl] and payload[tbl][key] ~= nil then
      return pandoc.Str(tostring(payload[tbl][key]))
    end
    return nil
  end
end

return {
  {
    Code = resolve_meta_python(load_numbers()),
    Pandoc = function (doc)
      local citations_by_property = {}
      local cito_edges = {}
      doc = doc:walk{Cite = extract_cito(citations_by_property, cito_edges)}
      doc.meta.cito_cites = citations_by_property

      local f = io.open('data/processed/cito_annotations.tsv', 'w')
      local props_by_key = {}
      local key_order = {}
      if f then
        f:write('citation_key\tcito_property\tcito_iri\n')
        local seen = {}
        for _, edge in ipairs(cito_edges) do
          local k = edge.key .. '\t' .. edge.prop
          if not seen[k] then
            seen[k] = true
            f:write(string.format('%s\tcito:%s\thttp://purl.org/spar/cito/%s\n',
              edge.key, edge.prop, edge.prop))
            if not props_by_key[edge.key] then
              props_by_key[edge.key] = {}
              table.insert(key_order, edge.key)
            end
            table.insert(props_by_key[edge.key], edge.prop)
          end
        end
        f:close()
      end

      -- Inject visible [cito:...] tags into bibliography entries (matching miadb-manuscript)
      local tex_lines = {}
      for _, key in ipairs(key_order) do
        local tags = {}
        for _, prop in ipairs(props_by_key[key]) do
          table.insert(tags, string.format('\\mbox{\\textbf{[cito:%s]}}', prop))
        end
        table.insert(tex_lines, string.format(
          '\\expandafter\\gdef\\csname cito@%s\\endcsname{\\space %s}',
          key, table.concat(tags, '\\space ')
        ))
      end
      if #tex_lines > 0 then
        table.insert(doc.blocks, 1, pandoc.RawBlock('latex', table.concat(tex_lines, '\n')))
      end

      -- Also support citeproc Div bibliography entries (HTML / DOCX / non-natbib)
      doc = doc:walk{
        Div = function(div)
          local cite_id = div.identifier and div.identifier:match('^ref%-(.+)$')
          if cite_id and props_by_key[cite_id] then
            local inlines = pandoc.List()
            for _, prop in ipairs(props_by_key[cite_id]) do
              inlines:insert(pandoc.Space())
              inlines:insert(pandoc.Strong{pandoc.Str('[cito:' .. prop .. ']')})
            end
            if # div.content > 0 and div.content[#div.content].t == 'Para' then
              div.content[#div.content].content:extend(inlines)
            end
            return div
          end
        end
      }

      return doc
    end
  }
}
