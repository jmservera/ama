#!/usr/bin/env pwsh
#Requires -Version 7.4
<#
.SYNOPSIS
Export complete authoring inputs or build and verify the current capstone deck.
.DESCRIPTION
Uses a pinned native template, an ordered JSON manifest and explicit media files.
Reuses the existing native-shape authoring functions; all outputs are external.
.PARAMETER Action
ExportSource creates inputs. Build and Verify use them; Render uses PowerPoint.
.PARAMETER RepoRoot
Repository containing docs/capstone/source.
.PARAMETER OutputDir
External directory for generated files and verification receipts.
.EXAMPLE
./Invoke-Capstone.ps1 -Action Build -RepoRoot . -OutputDir C:/scratch/capstone-run
.NOTES
No deployment, model call, publication, rubric score or canonical overwrite.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('ExportSource', 'Build', 'Verify', 'Render')]
    [string]$Action,
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$RepoRoot,
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$OutputDir
)
$ErrorActionPreference = 'Stop'

function Get-CanonicalSourceHash {
    param([string]$Path)
    $Encoding = [Text.UTF8Encoding]::new($false, $true)
    $Text = $Encoding.GetString([IO.File]::ReadAllBytes($Path))
    $Text = $Text.Replace("`r`n", "`n").Replace("`r", "`n")
    return Get-ByteHash $Encoding.GetBytes($Text)
}

function Resolve-LocalInput {
    param([string]$Root, [string]$Relative)
    if ([IO.Path]::IsPathRooted($Relative) -or $Relative -match '(^|[\\/])\.\.([\\/]|$)') { throw 'Input path must be relative without traversal' }
    $Path = [IO.Path]::GetFullPath((Join-Path $Root $Relative))
    $Ancestor = $Path
    while ($Ancestor -and $Ancestor -ne $Root) {
        $Item = Get-Item -LiteralPath $Ancestor -Force
        if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Input must not traverse links: $Relative" }
        $Ancestor = [IO.Path]::GetDirectoryName($Ancestor)
    }
    return $Path
}

function Get-MediaUsage {
    param($Archive, [string]$Part, $Definition = $null)
    $Used = @()
    foreach ($Number in 1..80) {
        $Entry = $Archive.GetEntry("ppt/slides/_rels/slide$Number.xml.rels")
        if (-not $Entry) { continue }
        $Relationships = Get-PartDocument $Archive $Entry.FullName
        foreach ($Relationship in $Relationships.DocumentElement.ChildNodes) {
            if ($Relationship.TargetMode -eq 'External') { continue }
            $Target = [Uri]::new([Uri]"https://package/ppt/slides/slide$Number.xml", [string]$Relationship.Target).AbsolutePath.TrimStart('/')
            if ($Target -ceq $Part) {
                $Physical = $Number
                if ($Definition.insertion) { $Physical = @($Definition.slides | Where-Object part_number -eq $Number)[0].number }
                $Used += $Physical
                break
            }
        }
    }
    return @($Used)
}

function Get-DeckPartNumber {
    param($Slide)
    if ($Slide.part_number) { return [int]$Slide.part_number }
    return [int]$Slide.number
}

function Get-DeckTemplateNumber {
    param($Slide)
    if ($Slide.baseline_number) { return [int]$Slide.baseline_number }
    return [int]$Slide.number
}

function Assert-DeckDefinition {
    param($Definition)
    if ($Definition.baseline -cne 'baseline.pptx') { throw 'Expected the pinned baseline' }
    if ($Definition.schema_version -eq 1) {
        if ($Definition.slide_count -ne 54 -or $Definition.slides.Count -ne 54 -or
            (@($Definition.slides.number) -join ',') -cne ((1..54) -join ',') -or $Definition.insertion) {
            throw 'Expected the complete ordered 54-slide manifest'
        }
        return
    }
    $Insertion = $Definition.insertion
    $Count = 55
    if ($Definition.schema_version -eq 3) { $Count = $Definition.slides.Count }
    if ($Definition.schema_version -eq 3 -and $Count -notin @(56, 62, 64, 65, 66, 67, 68)) { throw 'Unsupported slide manifest count' }
    if ($Definition.schema_version -notin @(2, 3) -or $Definition.slide_count -ne $Count -or
        $Definition.slides.Count -ne $Count -or (@($Definition.slides.number) -join ',') -cne ((1..$Count) -join ',') -or
        $Insertion.after_baseline_slide -ne 12 -or $Insertion.template_slide -ne 12 -or
        $Insertion.new_part_number -ne 55 -or $Insertion.code -cne 'S11A' -or $Insertion.narration_seconds -ne 45) {
        throw 'Only the declared single deployment-slide insertion is supported'
    }
    if ($Definition.schema_version -eq 3) {
        $Parts = @($Definition.slides | ForEach-Object { [int]$_.part_number })
        if (@($Parts | Select-Object -Unique).Count -ne $Parts.Count) { throw 'Baseline slide mapping changed' }
        $Order = @($Parts | Where-Object { $_ -le 56 } | Sort-Object)
        if (($Order -join ',') -cne ((1..56) -join ',')) { throw 'Baseline slide mapping changed' }
        if ((@($Parts | Where-Object { $_ -ge 57 } | Sort-Object) -join ',') -cne ((57..$Count) -join ',')) { throw 'Baseline slide mapping changed' }
        $Starts = @($Definition.sections | ForEach-Object { [int]$_.first_part })
        if (-not $Starts.Count -or @($Starts | Select-Object -Unique).Count -ne $Starts.Count -or $Starts[0] -ne [int]$Definition.slides[0].part_number -or
            @($Definition.sections | Where-Object { -not $_.name -or $_.first_part -notin $Parts }).Count -or
            (@($Starts | Where-Object { $_ -in $Parts } | ForEach-Object { [array]::IndexOf($Parts, $_) }) -join ',') -cne ((@($Starts | ForEach-Object { [array]::IndexOf($Parts, $_) } | Sort-Object) -join ','))) {
            throw 'Deck sections must start at declared pages in physical order'
        }
    }
    foreach ($Slide in $Definition.slides) {
        $Part = $Slide.number
        if ($Definition.schema_version -eq 3) { $Part = [int]$Slide.part_number }
        elseif ($Slide.number -eq 13) { $Part = 55 }
        elseif ($Slide.number -gt 13) { $Part-- }
        $Template = $Part
        if ($Part -eq 55) { $Template = 12 }
        if ($Part -eq 56) { $Template = 54 }
        if ($Part -ge 57) {
            $Template = $Slide.baseline_number
            $PersonaImages = @($Slide.images | Where-Object { $_ })
            if ($Template -notin @(28, 54) -or $Slide.layout -notin @('native', 'text') -or
                ($PersonaImages.Count -and ($Slide.code -cne 'S24' -or @($PersonaImages | Where-Object { $_.asset -cnotmatch '^(persona|icon)-[a-z0-9-]+$' }).Count))) {
                throw 'Appended pages must be native or text pages on an approved frame; only the persona page may carry persona images or icons'
            }
        }
        if ($Slide.part_number -ne $Part -or $Slide.baseline_number -ne $Template) { throw 'Baseline slide mapping changed' }
        if ($Part -eq 55 -and ($Slide.code -cne 'S11A' -or $Slide.layout -cne 'native' -or
            $Slide.images.Count -ne 1 -or $Slide.images[0].asset -cne 'architecture-azure-deployment' -or
            $Slide.notes -notmatch '(?m)^TIMING: 45 s')) { throw 'Inserted deployment-slide contract changed' }
        if ($Part -eq 55) {
            $ExpectedTiming = 'TIMING: 45 s for this added main-route slide · 11:40-12:25 on the 24:30 narration clock.'
            $NoteTiming = @([regex]::Matches($Slide.notes, '(?m)^TIMING:.*$') | ForEach-Object Value) -join "`n"
            $RevisedTiming = @($Slide.revised_notes | Where-Object { $_ -like 'TIMING:*' }) -join "`n"
            if ($NoteTiming -cne $ExpectedTiming -or $RevisedTiming -cne $ExpectedTiming) { throw 'Inserted deployment timing changed' }
        }
        if ($Part -eq 56 -and ($Slide.code -cne 'B28' -or $Slide.layout -cne 'native' -or $Slide.images)) {
            throw 'Only the declared native Tokenomics appendix is supported'
        }
        if ($Part -eq 66 -and ($Slide.code -cne 'QA' -or $Slide.number -le 1 -or $Slide.number -ge $Count -or
            $Definition.slides[$Slide.number - 2].code -cne 'S20' -or $Definition.slides[$Slide.number].code -cne 'QX' -or
            $Slide.layout -cne 'native' -or $Template -ne 54 -or $Slide.images)) {
            throw 'The thank-you slide must sit between additional content and the question index'
        }
    }
    if ($Definition.schema_version -eq 3) {
        Assert-PresentationRoute $Definition
        if ($Definition.appendix_route) { Assert-AppendixRoute $Definition }
    }
}

function Assert-AppendixRoute {
    param($Definition)
    $Route = $Definition.appendix_route
    $Codes = @($Route.steps.code)
    if ($Route.name -cne 'Discovery and UK sovereignty' -or $Route.slot_seconds -ne 360 -or
        @($Codes | Select-Object -Unique).Count -ne $Codes.Count -or
        'B12' -notin $Codes -or 'B22' -notin $Codes) {
        throw 'Invalid optional appendix route'
    }
    $Seconds = 0
    foreach ($Step in $Route.steps) {
        if ($Step.code -notmatch '^B\d+$' -or
            @($Definition.slides | Where-Object code -CEQ $Step.code).Count -ne 1 -or
            ($Step.seconds -isnot [long] -and $Step.seconds -isnot [int]) -or
            $Step.seconds -le 0 -or -not $Step.say.Trim()) {
            throw 'Invalid optional appendix step'
        }
        $Seconds += $Step.seconds
    }
    if ($Seconds -ne $Route.slot_seconds) { throw 'Optional appendix timing differs from its separate slot' }
}

function Assert-PresentationRoute {
    param($Definition)
    $Route = $Definition.presentation_route
    if ($Route.name -cne 'Pitch' -or $Route.slot_seconds -ne 2400 -or
        $Route.demo_after -cne 'S22' -or $Route.demo_seconds -ne 110 -or
        $Route.demo_source -cne 'docs/capstone/demo/runbook.md' -or
        $Route.steps.Count -lt 2 -or $Route.steps[0].code -cne 'S01' -or
        $Route.steps[-1].code -cne 'S23') {
        throw 'Invalid presentation route'
    }
    $Codes = @($Route.steps.code)
    if (@($Codes | Select-Object -Unique).Count -ne $Codes.Count -or ('B28' -notin $Codes -and 'S27' -notin $Codes) -or
        @($Codes | Where-Object { $_ -ceq $Route.demo_after }).Count -ne 1) {
        throw 'Pitch needs unique slides, value/cost evidence and one demo handoff'
    }
    $Seconds = [int]$Route.demo_seconds
    foreach ($Step in $Route.steps) {
        if (@($Definition.slides | Where-Object code -CEQ $Step.code).Count -lt 1 -or
            ($Step.seconds -isnot [long] -and $Step.seconds -isnot [int]) -or
            $Step.seconds -le 0 -or -not $Step.say.Trim()) { throw 'Invalid pitch step or missing spoken text' }
        $Seconds += $Step.seconds
    }
    $Buffer = 0
    if ($Route.buffer_seconds) {
        if ($Route.buffer_seconds -notin @(20, 30, 50)) { throw 'Expected a twenty-, thirty- or fifty-second delivery buffer' }
        $Buffer = [int]$Route.buffer_seconds
    }
    if ($Route.reserve_seconds -lt 120 -or $Seconds + $Buffer + $Route.reserve_seconds -ne $Route.slot_seconds) {
        throw 'Pitch timing must include the demo and a question reserve inside the 40-minute slot'
    }
}

function Update-AudienceCopy {
    param([byte[]]$Bytes, $Definition)
    if (-not $Definition.audience_copy_revision) { return ,$Bytes }
    if ($Definition.audience_copy_revision -cne 'owner-requested-2026-12-03') {
        throw 'Unrecognised audience-copy revision'
    }
    $Document = [xml]::new()
    $Document.PreserveWhitespace = $true
    $Document.LoadXml([Text.Encoding]::UTF8.GetString($Bytes))
    $Namespaces = Get-Namespaces $Document
    $Invariant = [Globalization.CultureInfo]::InvariantCulture
    $HadUsd = $Document.InnerText -match '\bUSD\b'
    foreach ($Text in $Document.SelectNodes('//a:t', $Namespaces)) {
        $Value = $Text.InnerText
        $Value = ConvertTo-AudienceCurrency $Value
        $Tokenomics = @($Definition.slides | Where-Object code -CEQ 'B28')[0].number
        $Value = $Value -replace 'Detail: B28\b', "Detail: page $Tokenomics"
        $Value = $Value -replace '\bDEMO-PROFILE-RELEASE-\d+\b', 'synthetic stand-in'
        $Value = $Value -replace '\bOQ-\d+\b', 'owner appointment'
        $Value = $Value -replace '#435 not accepted', 'acceptance pending'
        $Value = $Value -replace 'What you see: this deck', 'Dated delivery activity'
        $Value = $Value -replace '\bAnswers:\s*B\d+(?:\s*[·/]\s*B\d+)*', ''
        $Value = $Value -replace '\bTopic:\s*S\d+[A-Z]?\s*/\s*slide\s*', 'Topic: page '
        $Value = $Value -replace '\bQX\s*·\s*slide\s*', 'Index: page '
        $Value = $Value -replace '\bB\d+\s*[·/]\s*Index:\s*slide\s*', 'Index: page '
        $Value = $Value -replace '\bB\d+\s*·\s*(\d+)', '$1'
        $Value = $Value -replace '\bS\d{2}[A-Z]?\s*·?\s*', ''
        $Value = $Value -replace '\b(?:B\d{2}|E\d{2}|FR-\d{3})\b\s*[:·/]?\s*', ''
        $Value = $Value -replace '#\d+\b', ''
        $Value = $Value -replace ';\s*PRs?[\s,]*\.', '.'
        $Value = $Value -replace '^PR\s+requirements review$', 'Requirements review'
        $Value = $Value -replace '\s*\u00b7\s*AMA Plan[\s,]*\.?$', ''
        $Value = $Value -replace '\s*\u00b7\s*\(assessment\)', ''
        $Value = $Value -replace '\bPortal:\s*assess\s*\.', 'Resident portal: under assessment.'
        $Value = $Value -replace '\bPRD NFR-\d+', 'product requirements'
        $Value = $Value -replace '^Sources:\s*\.\s*', ''
        $Value = $Value -replace '^assumed workload;', 'Assumed workload;'
        $Value = $Value -replace '\. usage only\.', '. Usage only.'
        $Value = $Value -replace '^gpt-4\.1-mini \u00b7 gpt-4\.1$', 'GPT-4.1 nano · mini'
        $Value = $Value -replace '^Decision 1\s*$', 'Decision 1.1'
        $Value = $Value -replace '^gated candidate path$', 'gap check, gated'
        $Value = $Value -replace '\. controls coded', '. Controls coded'
        $Value = $Value -replace '^ACT 1 \u00b7 THE FORECAST', 'ACT 1 · THE OBJECTIVE'
        $Value = $Value -replace '^Forecast: every Zava home at EPC C by April 2030\.?', 'Objective: every Zava home at EPC C by April 2030.'
        $Value = $Value -replace '^FORECAST\s*$', 'TARGET'
        $Value = $Value -replace '^Forecast \u00b7 EHS 2024-25 .*$', "Zava's planning objective. Final EPC policy, not yet in force. Workload forecast: 15,600 homes."
        $Value = $Value -replace '^Forecast: 15,600 homes; assumed workload \+ secondary price', 'Workload forecast: 15,600 homes below EPC C; assumed price'
        if ($HadUsd -and $Value -match '^(?:Sources?\b|E\d+:|Forecast:)') {
            $Value = 'Historical scenario; GBP at USD 1.3028/GBP, 1 Dec 2026. Assumptions in notes.'
        }
        if ($Value -match '^Sources?:[\s.,/()·]*$') { $Value = 'Source details in speaker notes.' }
        $Text.InnerText = $Value.Trim(' ', [char]0x00B7)
    }
    return ,(Get-XmlBytes $Document)
}

function Get-ContentTypesBytes {
    param($Document)
    # The pinned baseline stores [Content_Types].xml with an ns0: prefix, which LibreOffice cannot load.
    $Text = [System.Text.Encoding]::UTF8.GetString((Get-XmlBytes $Document))
    $Text = $Text.Replace('xmlns:ns0=', 'xmlns=').Replace('<ns0:', '<').Replace('</ns0:', '</')
    return ,([System.Text.UTF8Encoding]::new($false).GetBytes($Text))
}

function Get-InsertionParts {
    param($Archive, $Definition)
    $Parts = @{}
    if (-not $Definition.insertion) { return ,$Parts }
    # Keep every old slide/notes part, ID, action and destination. Add only slide55,
    # its notes/relationships, and the four exact structural metadata members.
    $Presentation = Get-PartDocument $Archive 'ppt/presentation.xml'
    $Namespaces = Get-Namespaces $Presentation
    $Namespaces.AddNamespace('p14', 'http://schemas.microsoft.com/office/powerpoint/2010/main')
    $RelationshipNamespace = 'http://schemas.openxmlformats.org/package/2006/relationships'
    $List = $Presentation.SelectSingleNode('/p:presentation/p:sldIdLst', $Namespaces)
    if ($List.ChildNodes.Count -ne 54) { throw 'Insertion requires the immutable 54-slide baseline' }
    $NodeByPart = @{}
    foreach ($Number in 1..54) { $NodeByPart[$Number] = $List.ChildNodes[$Number - 1] }
    $Anchor = $List.ChildNodes[11]
    $Id = ([long]($List.ChildNodes | ForEach-Object { [long]$_.GetAttribute('id') } | Measure-Object -Maximum).Maximum) + 1
    $New = $Presentation.CreateElement('p', 'sldId', $Namespaces.LookupNamespace('p'))
    $New.SetAttribute('id', [string]$Id)
    [void]$New.SetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'rIdDeployment55')
    [void]$List.InsertAfter($New, $Anchor)
    $NodeByPart[55] = $New
    $SectionAnchor = $Presentation.SelectSingleNode("//p14:section/p14:sldIdLst/p14:sldId[@id='$($Anchor.GetAttribute('id'))']", $Namespaces)
    if (-not $SectionAnchor) { throw 'Deployment template is missing its native section' }
    $SectionId = $Presentation.CreateElement('p14', 'sldId', $Namespaces.LookupNamespace('p14'))
    $SectionId.SetAttribute('id', [string]$Id)
    [void]$SectionAnchor.ParentNode.InsertAfter($SectionId, $SectionAnchor)
    $Parts['ppt/presentation.xml'] = Get-XmlBytes $Presentation
    $Relationships = Get-PartDocument $Archive 'ppt/_rels/presentation.xml.rels'
    if ($Relationships.DocumentElement.ChildNodes | Where-Object Id -CEQ 'rIdDeployment55') { throw 'Insertion relationship collision' }
    $Relationship = $Relationships.CreateElement('Relationship', $RelationshipNamespace)
    $Relationship.SetAttribute('Id', 'rIdDeployment55')
    $Relationship.SetAttribute('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide')
    $Relationship.SetAttribute('Target', 'slides/slide55.xml')
    [void]$Relationships.DocumentElement.AppendChild($Relationship)
    $Parts['ppt/_rels/presentation.xml.rels'] = Get-XmlBytes $Relationships
    foreach ($Pair in @(
        @('ppt/slides/_rels/slide12.xml.rels', 'ppt/slides/_rels/slide55.xml.rels', '/notesSlide', '../notesSlides/notesSlide55.xml'),
        @('ppt/notesSlides/_rels/notesSlide12.xml.rels', 'ppt/notesSlides/_rels/notesSlide55.xml.rels', '/slide', '../slides/slide55.xml')
    )) {
        $Document = Get-PartDocument $Archive $Pair[0]
        $Matches = @($Document.DocumentElement.ChildNodes | Where-Object { $_.Type.EndsWith($Pair[2]) })
        if ($Matches.Count -ne 1) { throw 'Template slide/notes relationship is ambiguous' }
        $Matches[0].SetAttribute('Target', $Pair[3])
        $Parts[$Pair[1]] = Get-XmlBytes $Document
    }
    $Types = Get-PartDocument $Archive '[Content_Types].xml'
    foreach ($Pair in @(
        @('/ppt/slides/slide55.xml', 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'),
        @('/ppt/notesSlides/notesSlide55.xml', 'application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml')
    )) {
        $Override = $Types.CreateElement('Override', $Types.DocumentElement.NamespaceURI)
        $Override.SetAttribute('PartName', $Pair[0])
        $Override.SetAttribute('ContentType', $Pair[1])
        [void]$Types.DocumentElement.AppendChild($Override)
    }
    $Parts['[Content_Types].xml'] = Get-ContentTypesBytes $Types
    $App = Get-PartDocument $Archive 'docProps/app.xml'
    $AppNamespaces = [Xml.XmlNamespaceManager]::new($App.NameTable)
    $AppNamespaces.AddNamespace('ep', $App.DocumentElement.NamespaceURI)
    $AppNamespaces.AddNamespace('vt', 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes')
    foreach ($Name in @('Slides', 'Notes')) { $App.SelectSingleNode("/ep:Properties/ep:$Name", $AppNamespaces).InnerText = '55' }
    $Count = $App.SelectSingleNode("//vt:variant[vt:lpstr='Slide Titles']/following-sibling::vt:variant[1]/vt:i4", $AppNamespaces)
    if ($Count.InnerText -cne '54') { throw 'Unexpected native slide-title count' }
    $Count.InnerText = '55'
    $Titles = $App.SelectSingleNode('/ep:Properties/ep:TitlesOfParts/vt:vector', $AppNamespaces)
    if ($Titles.size -cne '57') { throw 'Unexpected native titles vector' }
    $Title = $App.CreateElement('vt', 'lpstr', $AppNamespaces.LookupNamespace('vt'))
    $Title.InnerText = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq 55 })[0].title
    [void]$Titles.InsertAfter($Title, $Titles.ChildNodes[14])
    $Titles.SetAttribute('size', '58')
    $Parts['docProps/app.xml'] = Get-XmlBytes $App
    if ($Definition.schema_version -eq 3) {
        $Titles.SetAttribute('size', '58')
        foreach ($Appended in @($Definition.slides | ForEach-Object { [int](Get-DeckPartNumber $_) } | Where-Object { $_ -ge 56 } | Sort-Object)) {
            $AppendedSpec = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq $Appended })[0]
            $AppendedTemplate = Get-DeckTemplateNumber $AppendedSpec
            $AppendedRelationship = "rIdAppended$Appended"
            $NewId = $Presentation.CreateElement('p', 'sldId', $Namespaces.LookupNamespace('p'))
            $NewId.SetAttribute('id', [string]($Id + $Appended - 55))
            [void]$NewId.SetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', $AppendedRelationship)
            [void]$List.AppendChild($NewId)
            $NodeByPart[$Appended] = $NewId
            $Relationship = $Relationships.CreateElement('Relationship', $RelationshipNamespace)
            $Relationship.SetAttribute('Id', $AppendedRelationship)
            $Relationship.SetAttribute('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide')
            $Relationship.SetAttribute('Target', "slides/slide$Appended.xml")
            [void]$Relationships.DocumentElement.AppendChild($Relationship)
            foreach ($Pair in @(
                @("ppt/slides/_rels/slide$AppendedTemplate.xml.rels", "ppt/slides/_rels/slide$Appended.xml.rels", '/notesSlide', "../notesSlides/notesSlide$Appended.xml"),
                @("ppt/notesSlides/_rels/notesSlide$AppendedTemplate.xml.rels", "ppt/notesSlides/_rels/notesSlide$Appended.xml.rels", '/slide', "../slides/slide$Appended.xml")
            )) {
                $Document = Get-PartDocument $Archive $Pair[0]
                $Matches = @($Document.DocumentElement.ChildNodes | Where-Object { $_.Type.EndsWith($Pair[2]) })
                if ($Matches.Count -ne 1) { throw 'Appended template relationship ambiguous' }
                $Matches[0].SetAttribute('Target', $Pair[3])
                $Parts[$Pair[1]] = Get-XmlBytes $Document
            }
            foreach ($Pair in @(
                @("/ppt/slides/slide$Appended.xml", 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml'),
                @("/ppt/notesSlides/notesSlide$Appended.xml", 'application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml')
            )) {
                $Override = $Types.CreateElement('Override', $Types.DocumentElement.NamespaceURI)
                $Override.SetAttribute('PartName', $Pair[0])
                $Override.SetAttribute('ContentType', $Pair[1])
                [void]$Types.DocumentElement.AppendChild($Override)
            }
            $Title = $App.CreateElement('vt', 'lpstr', $AppNamespaces.LookupNamespace('vt'))
            $Title.InnerText = $AppendedSpec.title
            [void]$Titles.AppendChild($Title)
        }
        # Physical order, section membership and the title list all follow the manifest order.
        $TitleNodes = @($Titles.ChildNodes)
        $TitleByPart = @{}
        foreach ($Slide in $Definition.slides) {
            $PartNumber = [int](Get-DeckPartNumber $Slide)
            if ($PartNumber -le 12) { $TitleByPart[$PartNumber] = $TitleNodes[2 + $PartNumber].InnerText }
            elseif ($PartNumber -le 54) { $TitleByPart[$PartNumber] = $TitleNodes[3 + $PartNumber].InnerText }
            else { $TitleByPart[$PartNumber] = $Slide.title }
        }
        foreach ($Node in @($TitleNodes | Select-Object -Skip 3)) { [void]$Titles.RemoveChild($Node) }
        foreach ($Slide in $Definition.slides) {
            [void]$List.AppendChild($NodeByPart[[int](Get-DeckPartNumber $Slide)])
            $Title = $App.CreateElement('vt', 'lpstr', $AppNamespaces.LookupNamespace('vt'))
            $Title.InnerText = $TitleByPart[[int](Get-DeckPartNumber $Slide)]
            [void]$Titles.AppendChild($Title)
        }
        $SectionList = $Presentation.SelectSingleNode('//p14:sectionLst', $Namespaces)
        foreach ($OldSection in @($SectionList.SelectNodes('p14:section', $Namespaces))) { [void]$SectionList.RemoveChild($OldSection) }
        $CurrentSection = $null
        foreach ($Slide in $Definition.slides) {
            $PartNumber = [int](Get-DeckPartNumber $Slide)
            $Start = @($Definition.sections | Where-Object { [int]$_.first_part -eq $PartNumber })
            if ($Start.Count) {
                $Section = $Presentation.CreateElement('p14', 'section', $Namespaces.LookupNamespace('p14'))
                $Section.SetAttribute('name', $Start[0].name)
                $Section.SetAttribute('id', '{' + ([guid]::new([Security.Cryptography.MD5]::HashData([Text.Encoding]::UTF8.GetBytes([string]$Start[0].name)))).ToString().ToUpperInvariant() + '}')
                $CurrentSection = $Presentation.CreateElement('p14', 'sldIdLst', $Namespaces.LookupNamespace('p14'))
                [void]$Section.AppendChild($CurrentSection)
                [void]$SectionList.AppendChild($Section)
            }
            $SectionSlide = $Presentation.CreateElement('p14', 'sldId', $Namespaces.LookupNamespace('p14'))
            $SectionSlide.SetAttribute('id', $NodeByPart[$PartNumber].GetAttribute('id'))
            [void]$CurrentSection.AppendChild($SectionSlide)
        }
        foreach ($Name in @('Slides', 'Notes')) { $App.SelectSingleNode("/ep:Properties/ep:$Name", $AppNamespaces).InnerText = [string]$Definition.slide_count }
        $Count.InnerText = [string]$Definition.slide_count
        $Titles.SetAttribute('size', [string]($Definition.slide_count + 3))
        $Shows = $Presentation.CreateElement('p', 'custShowLst', $Namespaces.LookupNamespace('p'))
        $Routes = @()
        if ($Definition.appendix_route) { $Routes += $Definition.appendix_route }
        for ($Index = 0; $Index -lt $Routes.Count; $Index++) {
            $Show = $Presentation.CreateElement('p', 'custShow', $Namespaces.LookupNamespace('p'))
            $Show.SetAttribute('name', $Routes[$Index].name)
            $Show.SetAttribute('id', [string]$Index)
            $ShowSlides = $Presentation.CreateElement('p', 'sldLst', $Namespaces.LookupNamespace('p'))
            foreach ($Step in $Routes[$Index].steps) {
                $Spec = @($Definition.slides | Where-Object code -CEQ $Step.code)[0]
                $Target = "slides/slide$(Get-DeckPartNumber $Spec).xml"
                $Ref = @($Relationships.DocumentElement.ChildNodes | Where-Object Target -CEQ $Target)
                if ($Ref.Count -ne 1) { throw 'Custom show target ambiguous' }
                $Node = $Presentation.CreateElement('p', 'sld', $Namespaces.LookupNamespace('p'))
                [void]$Node.SetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', $Ref[0].Id)
                [void]$ShowSlides.AppendChild($Node)
            }
            [void]$Show.AppendChild($ShowSlides)
            [void]$Shows.AppendChild($Show)
        }
        if ($Routes.Count) {
            $ShowAnchor = $Presentation.SelectSingleNode('/p:presentation/p:defaultTextStyle', $Namespaces)
            if (-not $ShowAnchor) { throw 'Pinned baseline default text style is missing' }
            [void]$Presentation.DocumentElement.InsertBefore($Shows, $ShowAnchor)
        }
        $Parts['ppt/presentation.xml'] = Get-XmlBytes $Presentation
        $Parts['ppt/_rels/presentation.xml.rels'] = Get-XmlBytes $Relationships
        $Parts['[Content_Types].xml'] = Get-ContentTypesBytes $Types
        $Parts['docProps/app.xml'] = Get-XmlBytes $App
    }
    return ,$Parts
}

function Get-BaselinePhysicalMap {
    param($Definition)
    $Map = @{}
    foreach ($Slide in $Definition.slides) {
        $Part = [int](Get-DeckPartNumber $Slide)
        if ($Part -le 54) { $Map[$Part] = [int]$Slide.number }
    }
    # A reference to page 56 in revised notes means the Tokenomics appendix.
    $Tokenomics = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq 56 })
    if ($Tokenomics.Count) { $Map[56] = [int]$Tokenomics[0].number }
    return $Map
}

function Convert-BaselineSlideNumber {
    param([string]$Value, $Definition)
    $Number = [int]$Value
    $Map = Get-BaselinePhysicalMap $Definition
    if ($Map.ContainsKey($Number)) { $Number = $Map[$Number] }
    return [string]$Number
}

function Update-BaselineNavigationNumbers {
    param([string]$Text, $Definition)
    # One baseline-to-physical mapping for page/slide/index references, with or
    # without a space and with range endpoints; delimiters are preserved.
    $Map = Get-BaselinePhysicalMap $Definition
    return [regex]::Replace($Text, '(?i)\b(pages?|slides?|index)( ?)(\d+)(?:([-\u2013/])(\d+))?\b', {
        param($Match)
        $First = [int]$Match.Groups[3].Value
        if ($Map.ContainsKey($First)) { $First = $Map[$First] }
        $Result = $Match.Groups[1].Value + $Match.Groups[2].Value + [string]$First
        if ($Match.Groups[4].Success) {
            $Second = [int]$Match.Groups[5].Value
            if ($Map.ContainsKey($Second)) { $Second = $Map[$Second] }
            $Result += $Match.Groups[4].Value + [string]$Second
        }
        return $Result
    })
}

function Update-RouteNote {
    param([string]$Text, [int]$PartNumber, $Definition)
    if (-not $Definition.insertion) { return $Text }
    if ($PartNumber -lt 55) { $Text = Update-BaselineNavigationNumbers $Text $Definition }
    if ($PartNumber -le 26) {
        $Timing = [regex]::Match($Text, '(?m)^TIMING: (\d+) s.*?(\d\d):(\d\d)-(\d\d):(\d\d)')
        if (-not $Timing.Success) { throw 'Main-route timing source is missing' }
        $Start = [int]$Timing.Groups[2].Value * 60 + [int]$Timing.Groups[3].Value
        $End = [int]$Timing.Groups[4].Value * 60 + [int]$Timing.Groups[5].Value
        if ($PartNumber -ge 13) { $Start += 45; $End += 45 }
        $Window = ('{0:00}:{1:00}-{2:00}:{3:00}' -f [Math]::Floor($Start / 60), ($Start % 60), [Math]::Floor($End / 60), ($End % 60))
        $Text += "`nCURRENT ROUTE TIMING: $($Timing.Groups[1].Value) s (builds share one slot); $Window on the 24:30 clock. Original TIMING is retained source provenance."
    }
    return $Text
}

function Update-VisibleNavigation {
    param([byte[]]$Bytes, [int]$PartNumber, $Definition)
    if (-not $Definition.insertion -or $PartNumber -lt 27 -or ($PartNumber -gt 54 -and $PartNumber -ne 56)) { return ,$Bytes }
    $Document = [xml]::new()
    $Document.PreserveWhitespace = $true
    $Document.LoadXml([Text.Encoding]::UTF8.GetString($Bytes))
    $Namespaces = Get-Namespaces $Document
    foreach ($Text in $Document.SelectNodes('//a:t', $Namespaces)) {
        # Only the baseline's explicit index/topic/answer numbering labels.
        # No financial text, question wording, font, geometry or action changes.
        if ($Text.InnerText -match '^(?:QX · slide |B\d\d · Index: slide |Topic: S\d\d / slide )\d+$') {
            $Text.InnerText = [regex]::Replace($Text.InnerText, '\d+$', {
                param($Match)
                return Convert-BaselineSlideNumber $Match.Value $Definition
            })
        } elseif ($PartNumber -eq 27 -and $Text.InnerText -match '^B\d\d · \d+\s') {
            $Text.InnerText = [regex]::Replace($Text.InnerText, '^(B\d\d · )(\d+)', {
                param($Match)
                return $Match.Groups[1].Value + (Convert-BaselineSlideNumber $Match.Groups[2].Value $Definition)
            })
        }
    }
    return ,(Get-XmlBytes $Document)
}

function Export-AuthoringSource {
    param([string]$TemplatePath, [string]$Output)
    $SourceRoot = Join-Path $Output 'source'
    if (Test-Path -LiteralPath $SourceRoot) { throw 'ExportSource requires a new source output directory' }
    [void][IO.Directory]::CreateDirectory((Join-Path $SourceRoot 'assets/media'))
    $Archive = [IO.Compression.ZipFile]::OpenRead($TemplatePath)
    try {
        $Slides = @(foreach ($Number in 1..54) {
            $Inventory = Get-SlideInventory $Archive $Number
            $Heading = ($Inventory.notes -split "`n")[0] -split ' \| ', 2
            [ordered]@{
                number = $Number; code = $Heading[0]; title = $Heading[-1]
                layout = 'baseline'; notes = $Inventory.notes
            }
        })
        $Media = @(foreach ($Entry in $Archive.Entries | Where-Object FullName -like 'ppt/media/*') {
            if ($Entry.FullName -notmatch '^ppt/media/[^/]+$') { throw 'Unexpected nested media path' }
            $Bytes = Get-PartBytes $Archive $Entry.FullName
            $Relative = 'assets/media/' + [IO.Path]::GetFileName($Entry.FullName)
            [IO.File]::WriteAllBytes((Join-Path $SourceRoot $Relative), $Bytes)
            [ordered]@{
                part = $Entry.FullName; path = $Relative; sha256 = Get-ByteHash $Bytes
                slides = @(Get-MediaUsage $Archive $Entry.FullName)
                provenance = 'Owner-supplied native Cowork deck. Embedded source bytes retained; individual original URL, prompt and licence are not established by extraction.'
                clearance = 'Repository clearance was recorded for the supplied Cowork outputs; no new external-publication clearance is inferred.'
            }
        })
        [ordered]@{
            schema_version = 1; baseline = 'baseline.pptx'
            baseline_sha256 = (Get-FileHash $TemplatePath -Algorithm SHA256).Hash.ToLowerInvariant()
            assets = 'assets/catalog.json'; slide_count = 54; slides = $Slides
        } | ConvertTo-Json -Depth 20 | Set-Content (Join-Path $SourceRoot 'slides.json') -Encoding utf8NoBOM
        [ordered]@{ schema_version = 1; media = $Media } | ConvertTo-Json -Depth 10 |
            Set-Content (Join-Path $SourceRoot 'assets/catalog.json') -Encoding utf8NoBOM
        Write-Output "Exported 54 slide definitions/notes and $($Media.Count) original embedded assets. Native template owns baseline layouts."
    } finally { $Archive.Dispose() }
}

    function Update-NavigationNote {
        param([string]$Text)
        $Current = 'NAVIGATION: Native buttons retain fixed slide-jump destinations, not Last Slide Viewed. Return deliberately to the actual interrupted page; the Topic button has a fixed destination. PDF reader history is viewer-specific.'
        $Text = [regex]::Replace($Text, '(?m)^NAVIGATION \(PR438 correction\):[^\r\n]*', $Current)
        $Text = $Text.Replace('Return to caller uses Last Slide Viewed; separate topic link S18 slide 21 only for index entry.', 'Native buttons use fixed slide jumps, not dynamic caller return. Navigate deliberately to the interrupted page; topic S18 slide 21 is fixed.')
        $Text = $Text.Replace('Return to caller: Last Slide Viewed; separate topic S10 slide 11 for index entry only.', 'Native buttons use fixed slide jumps, not dynamic caller return. Navigate deliberately to the interrupted page; topic S10 slide 11 is fixed.')
        $Text = $Text.Replace('Return to caller via Last Slide Viewed; fixed topic S18 slide 21 only for index entry.', 'Native buttons use fixed slide jumps, not dynamic caller return. Navigate deliberately to the interrupted page; topic S18 slide 21 is fixed.')
        return $Text
    }

function Test-CostStatusRevision {
    param($Definition)
    if (-not $Definition.cost_status_revision) { return $false }
    if ($Definition.cost_status_revision -cne 'owner-approved-2026-11-08-status-only') {
        throw 'Unrecognised protected cost-status revision'
    }
    return $true
}

function Get-AzureCostSummaryElements {
    param($Definition)
    $Slide = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq 6 })[0]
    if (-not $Slide.azure_cost_summary) { return @() }
    if ($Slide.azure_cost_summary -cne 'owner-requested-2026-11-27' -or
        $Slide.layout -cne 'baseline' -or $Slide.replacements -or $Slide.elements -or
        $Slide.images -or $Slide.revised_notes) {
        throw 'Only the fixed additive Azure summary is approved on the forecast slide'
    }
    $ModelPath = Resolve-LocalInput (Join-Path $RepoRoot 'docs/capstone/source') 'azure-cost-model-2026-11-27.json'
    $Model = Get-Content -LiteralPath $ModelPath -Raw | ConvertFrom-Json
    return @(
        [pscustomobject]@{
            key = 'azure-monthly-summary'; box = @(6.9, 6.16, 5.833, 0.28)
            text = "Azure: $($Model.display.monthly)/month, AI included"
            size = 16; bold = $true; color = '173F35'
        }
        [pscustomobject]@{
            key = 'azure-monthly-limit'; box = @(6.9, 6.46, 5.833, 0.23)
            text = "Planning, not a bill. Persistent: $($Model.display.persistent)/month. Detail: B28."
            size = 12; color = '50655E'
        }
    )
}

function Update-AzureCostSummaryNote {
    param([string]$Text, [int]$Number, $Definition)
    if ($Number -ne 6 -or -not $Definition) { return $Text }
    $Elements = @(Get-AzureCostSummaryElements $Definition)
    if (-not $Elements.Count) { return $Text }
    return $Text + "`nAZURE PLANNING UPDATE, 2 DECEMBER (revised from 27 NOVEMBER): " +
        ($Elements.text -join '. ') +
        ' Public retail thirty-day scenario assuming a 12 hour, 5 day uptime window with one replica of each app (four is a ceiling not expected to be reached), not full project TCO, production forecast, approved spending or a maximum invoice. Scale-to-zero reduces app compute; provisioned SQL and other persistent services remain, and scheduled jobs continue overnight. Historical whole-cohort inference and GBP works/grants above retain their original assumptions and must not be added or compared without compatible periods and approved FX. Source: docs/capstone/source/azure-cost-model-2026-11-27.json (file name kept; revised 2 December 2026).'
}

function Get-CostStatusReplacements {
    param([int]$Number)
    if ($Number -eq 21) {
        return @(
            [pscustomobject]@{ id = 63877; from = 'controls proposed'; to = 'controls coded' }
            [pscustomobject]@{ id = 64007; from = 'IN PLACE'; to = 'CODED' }
            [pscustomobject]@{ id = 64042; from = 'NEXT'; to = 'HELD' }
            [pscustomobject]@{ id = 64061; from = 'proposed money budgets per task and period'; to = 'spending limit: Finance decides' }
            [pscustomobject]@{ id = 64061; from = 'per-request call and depth limits'; to = 'people and integration: sized in the pilot' }
            [pscustomobject]@{ id = 64024; from = 'finite calls, tokens and expiry per authority'; to = 'every assistant call metered' }
            [pscustomobject]@{ id = 64024; from = 'usage captured on the assistant path'; to = 'usage recorded for each task' }
            [pscustomobject]@{ id = 64061; from = 'accepted-outcome cost: not yet measured'; to = 'accepted-outcome cost: measured in the pilot' }
            [pscustomobject]@{ id = 65964; from = 'Unknown'; to = 'Yours to set' }
            [pscustomobject]@{ id = 65964; from = 'No accepted-outcome'; to = 'The pilot measures what' }
            [pscustomobject]@{ id = 65964; from = 'unit cost established'; to = 'one accepted home costs' }
            [pscustomobject]@{ id = 63962; from = 'Full project TCO and accepted-outcome cost remain unknown.'; to = 'The pilot measures what one accepted home costs.' }
        )
    }
    if ($Number -eq 52) {
        return @(
            [pscustomobject]@{ id = 21807; from = 'DESIGNED · NEXT MILESTONE'; to = 'SOURCE-CODED · GATED' }
            [pscustomobject]@{ id = 21877; from = 'Not hard currency or request-depth limits.'; to = 'Coded money / request-depth admission.' }
            [pscustomobject]@{ id = 21897; from = 'Proposed: not run'; to = 'Live gates: not run' }
            [pscustomobject]@{ id = 21918; from = 'Complete attribution; task/period money stops'; to = 'Full attribution; live money-stop proof' }
            [pscustomobject]@{ id = 21918; from = 'Request/depth bounds; billing reconciliation.'; to = 'Request-bound proof; billing reconciliation.' }
        )
    }
    return @()
}

function Update-CostStatusNote {
    param([string]$Text, [int]$Number, [bool]$Enabled)
    if (-not $Enabled) { return $Text }
    $From = $null
    $To = $null
    if ($Number -eq 21) {
        $From = 'Complete metering and task, period and request-depth controls remain proposed.'
        $To = 'Task/period money and root call/depth admission are source-coded; live approval and full billing remain unproved.'
    } elseif ($Number -eq 52) {
        $From = 'Complete attribution, task/period monetary budgets with hard termination, per-request calls/depth and billing reconciliation are proposed'
        $To = 'Task/period monetary and root call/depth admission are source-coded; complete attribution and billing reconciliation remain unproved'
    }
    if (-not $From) { return $Text }
    if ($From -match '\d|\b(?:USD|GBP|EUR)\b' -or $To -match '\d|\b(?:USD|GBP|EUR)\b') {
        throw 'Cost-status note substitution must not contain financial numbers or currencies'
    }
    if (($Text.Split(@([string]$From), [StringSplitOptions]::None).Count - 1) -ne 1) {
        throw "Expected one fixed cost-status note fragment on page $Number"
    }
    return $Text.Replace($From, $To)
}

function Assert-CostSlide {
    param($BaselineArchive, $CandidateArchive, [int]$Number, [bool]$StatusRevision, $Definition = $null)
    $Name = "ppt/slides/slide$Number.xml"
    $Before = Get-PartBytes $BaselineArchive $Name
    $Expected = $Before
    if ($StatusRevision -and $Number -in @(21, 52)) {
        $Replacements = @(Get-CostStatusReplacements $Number)
        foreach ($Replacement in $Replacements) {
            if ($Replacement.from -match '\d|\b(?:USD|GBP|EUR)\b' -or $Replacement.to -match '\d|\b(?:USD|GBP|EUR)\b') {
                throw 'Cost-status substitutions must not contain financial numbers or currencies'
            }
        }
        $Expected = Set-TargetedPart $BaselineArchive $Name $Replacements @() $Number
    }
    $StatusUpdated = ((Get-ByteHash $Before) -cne (Get-ByteHash $Expected))
    $Summary = @()
    if ($Number -eq 6 -and $Definition) {
        $Summary = @(Get-AzureCostSummaryElements $Definition)
        if ($Summary.Count) { $Expected = Set-TargetedPart $BaselineArchive $Name @() $Summary $Number }
    }
    $BeforeNavigation = $Expected
    $Expected = Update-VisibleNavigation $Expected $Number $Definition
    $NavigationUpdated = (Get-ByteHash $BeforeNavigation) -cne (Get-ByteHash $Expected)
    $Expected = Update-AudienceCopy $Expected $Definition
    $Actual = Get-PartBytes $CandidateArchive $Name
    if ((Get-ByteHash $Expected) -cne (Get-ByteHash $Actual)) {
        throw "Protected cost slide changed beyond the fixed approved status words: $Number"
    }
    $BeforeCost = Get-SlideInventory $BaselineArchive $Number
    $AfterCost = Get-SlideInventory $CandidateArchive $Number
    $ExpectedNotes = Update-CostStatusNote (Update-NavigationNote $BeforeCost.notes) $Number $StatusRevision
    $ExpectedNotes = Update-RouteNote $ExpectedNotes $Number $Definition
    $ExpectedNotes = Update-AzureCostSummaryNote $ExpectedNotes $Number $Definition
    $ExpectedNotes = Update-PitchNotes $ExpectedNotes $Number $Definition
    if ($AfterCost.notes -cne $ExpectedNotes) {
        throw "Protected cost note changed beyond fixed navigation/status corrections: $Number"
    }
    return [pscustomobject]@{
        status_updated = $StatusUpdated
        navigation_labels_updated = $NavigationUpdated
        notes_updated = ($AfterCost.notes -cne $BeforeCost.notes)
        azure_summary_added = ($Summary.Count -gt 0)
    }
}

function Add-IndexLinks {
    param($Archive, $Parts, $Slide, [int]$PartNumber)
    $Name = "ppt/slides/slide$PartNumber.xml"
    $RelationshipName = "ppt/slides/_rels/slide$PartNumber.xml.rels"
    $Document = [xml]::new()
    $Document.PreserveWhitespace = $true
    $Document.LoadXml([Text.Encoding]::UTF8.GetString($Parts[$Name]))
    $Namespaces = Get-Namespaces $Document
    $Relationships = [xml]::new()
    $Relationships.PreserveWhitespace = $true
    if ($Parts.ContainsKey($RelationshipName)) { $Relationships.LoadXml([Text.Encoding]::UTF8.GetString($Parts[$RelationshipName])) }
    else { $Relationships.LoadXml([Text.Encoding]::UTF8.GetString((Get-PartBytes $Archive $RelationshipName))) }
    $RelationshipNamespace = $Relationships.DocumentElement.NamespaceURI
    $OfficeRelationships = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    foreach ($Link in @($Slide.index_links)) {
        $Shape = @($Document.SelectNodes("//p:sp[p:nvSpPr/p:cNvPr[@name='Story-$($Slide.number)-$($Link.key)']]", $Namespaces))
        if ($Shape.Count -ne 1) { throw "Index link target is missing: $($Link.key)" }
        $Target = $Link.part
        $Id = "rIdJump$($Link.key)"
        $Click = $Document.CreateElement('a', 'hlinkClick', $Namespaces.LookupNamespace('a'))
        [void]$Click.SetAttribute('id', $OfficeRelationships, $Id)
        $Click.SetAttribute('action', 'ppaction://hlinksldjump')
        [void]$Shape[0].SelectSingleNode('p:nvSpPr/p:cNvPr', $Namespaces).AppendChild($Click)
        $Relationship = $Relationships.CreateElement('Relationship', $RelationshipNamespace)
        $Relationship.SetAttribute('Id', $Id)
        $Relationship.SetAttribute('Type', "$OfficeRelationships/slide")
        $Relationship.SetAttribute('Target', "slide$Target.xml")
        [void]$Relationships.DocumentElement.AppendChild($Relationship)
    }
    return [pscustomobject]@{ slide = (Get-XmlBytes $Document); rels = (Get-XmlBytes $Relationships) }
}

function Remove-TemplateShapes {
    param([byte[]]$Bytes, $Slide)
    $Document = [xml]::new()
    $Document.PreserveWhitespace = $true
    $Document.LoadXml([Text.Encoding]::UTF8.GetString($Bytes))
    $Namespaces = Get-Namespaces $Document
    $Tree = $Document.SelectSingleNode('/p:sld/p:cSld/p:spTree', $Namespaces)
    foreach ($Id in @($Slide.drop_ids)) {
        $Target = @($Tree.SelectNodes("p:sp[p:nvSpPr/p:cNvPr[@id='$Id']] | p:pic[p:nvPicPr/p:cNvPr[@id='$Id']]", $Namespaces))
        if ($Target.Count -ne 1) { throw "Template shape to drop is missing or ambiguous: $Id" }
        [void]$Tree.RemoveChild($Target[0])
    }
    if ($Slide.drop_navigation) {
        foreach ($Shape in @($Tree.ChildNodes)) {
            if ($Shape.LocalName -in @('nvGrpSpPr', 'grpSpPr', 'extLst')) { continue }
            if ($Shape.SelectNodes('.//a:hlinkClick | .//a:hlinkMouseOver', $Namespaces).Count) { [void]$Tree.RemoveChild($Shape) }
        }
    }
    return ,(Get-XmlBytes $Document)
}

function Get-RouteWindows {
    param($Definition)
    $Windows = @{}
    $Route = $Definition.presentation_route
    $Elapsed = 0
    foreach ($Step in $Route.steps) {
        $Windows[$Step.code] = [pscustomobject]@{ start = $Elapsed; end = $Elapsed + $Step.seconds; seconds = $Step.seconds; step = $Step }
        $Elapsed += $Step.seconds
        if ($Step.code -ceq $Route.demo_after) {
            $Windows['demo'] = [pscustomobject]@{ start = $Elapsed; end = $Elapsed + $Route.demo_seconds; seconds = $Route.demo_seconds; step = $null }
            $Elapsed += $Route.demo_seconds
        }
    }
    return $Windows
}

function Format-Clock {
    param([int]$Seconds)
    return ('{0:00}:{1:00}' -f [Math]::Floor($Seconds / 60), ($Seconds % 60))
}

function ConvertTo-AudienceCurrency {
    param([string]$Value)
    $Invariant = [Globalization.CultureInfo]::InvariantCulture
    if ($Value -match '\bGBP 1 = USD [\d.]+') { return $Value }
    $Value = [regex]::Replace($Value, '\b(about )?(\d+(?:\.\d+)?) US cents\b', {
        param($Match)
        $Pence = [decimal]::Parse($Match.Groups[2].Value, $Invariant) / [decimal]1.3028
        'about ' + [Math]::Round($Pence, 0).ToString('N0', $Invariant) + ' pence'
    })
    $Value = [regex]::Replace($Value, '\bUSD\s+(\d[\d,]*(?:\.\d+)?(?:[-/]\d[\d,]*(?:\.\d+)?)*)', {
        param($Match)
        $Converted = [regex]::Replace($Match.Groups[1].Value, '\d[\d,]*(?:\.\d+)?', {
            param($Number)
            $Amount = $Number.Value
            $Result = [decimal]::Parse($Amount, $Invariant) / [decimal]1.3028
            $Format = 'N2'
            if ($Amount -match '\.\d{3,}') { $Format = 'N6' }
            if ($Result -lt 0.01) { $Format = 'N8' }
            $Result.ToString($Format, $Invariant)
        })
        'GBP ' + $Converted
    })
    return ($Value -replace '\bUSD\b', 'GBP')
}

function Update-PitchNotes {
    param([string]$Text, [int]$PartNumber, $Definition)
    if (-not $Definition.notes_clock_revision) { return $Text }
    if ($Definition.notes_clock_revision -cne 'owner-requested-2026-12-03') { throw 'Unrecognised notes-clock revision' }
    $Slide = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq $PartNumber })[0]
    $Windows = Get-RouteWindows $Definition
    $Step = $null
    if ($Windows.ContainsKey($Slide.code) -and $Slide.code -cne 'demo') { $Step = $Windows[$Slide.code] }
    $Lines = @($Text -split "`n" | ForEach-Object { $_.TrimEnd("`r") -replace '\bForecast: every Zava home at EPC C by April 2030\.', 'Objective: every Zava home at EPC C by April 2030.' })
    $Kept = @()
    foreach ($Line in $Lines) {
        if ($Line -match '^(?:TIMING|CURRENT ROUTE TIMING|PITCH CLOCK|DEMO-FIRST PITCH):') { continue }
        if ($Step -and $Line -match '^SAY: ') { continue }
        if ($Line -match '^(?:SAY\b|SHORT ANSWER\b)') { $Line = ConvertTo-AudienceCurrency $Line }
        $Kept += $Line
    }
    if ($Step) {
        $Clock = "PITCH CLOCK: $(Format-Clock $Step.start)-$(Format-Clock $Step.end) ($($Step.seconds) s) on the pitch clock. SAY: $($Step.step.say)"
    } else {
        $Clock = 'PITCH CLOCK: not on the spoken route; use this page only to answer a question.'
    }
    $Result = @($Kept[0], $Clock) + @($Kept | Select-Object -Skip 1)
    return ($Result -join "`n")
}

function Get-DeckRevision {
    param($Archive, $Definition, [string]$Root)
    $Parts = Get-InsertionParts $Archive $Definition
    $CostStatusRevision = Test-CostStatusRevision $Definition
    foreach ($Slide in $Definition.slides) {
        if ($Slide.revised_notes) {
            $NoteCode = ([string]$Slide.revised_notes[0] -split ' \| ', 2)[0]
            if ($NoteCode -cne $Slide.code) { throw "Revised notes ID $NoteCode does not match page $($Slide.number)/$($Slide.code)" }
        }
        foreach ($Source in @($Slide.sources)) {
            if ($Source) { [void](Resolve-LocalInput $RepoRoot $Source) }
        }
        $PartNumber = Get-DeckPartNumber $Slide
        $TemplateNumber = Get-DeckTemplateNumber $Slide
        $Name = "ppt/slides/slide$PartNumber.xml"
        if ($Slide.layout -eq 'native') { $Parts[$Name] = Set-StorySlide $Archive $Slide $TemplateNumber }
        elseif ($Slide.layout -eq 'text') {
            $Parts[$Name] = Set-TargetedPart $Archive "ppt/slides/slide$TemplateNumber.xml" $Slide.replacements @($Slide.elements | Where-Object { $null -ne $_ }) $Slide.number
            foreach ($Replacement in $Slide.replacements | Where-Object { $_.box }) {
                $Box = @($Replacement.box)
                if (-not $Replacement.id -or $Box.Count -ne 4 -or $Box[0] -lt 0.5 -or $Box[1] -lt 0.5 -or
                    $Box[2] -le 0 -or $Box[3] -le 0 -or $Box[0] + $Box[2] -gt 12.834 -or $Box[1] + $Box[3] -gt 7.0) {
                    throw 'Text-only bounds correction is invalid'
                }
                $TextDocument = [xml]::new()
                $TextDocument.PreserveWhitespace = $true
                $TextDocument.LoadXml([Text.Encoding]::UTF8.GetString($Parts[$Name]))
                $TextNamespaces = Get-Namespaces $TextDocument
                $Shape = $TextDocument.SelectSingleNode("//p:sp[p:nvSpPr/p:cNvPr[@id='$($Replacement.id)']]", $TextNamespaces)
                if (-not $Shape) { throw 'Text bounds target missing' }
                $Transform = $Shape.SelectSingleNode('p:spPr/a:xfrm', $TextNamespaces)
                $Offset = $Transform.SelectSingleNode('a:off', $TextNamespaces)
                $Extent = $Transform.SelectSingleNode('a:ext', $TextNamespaces)
                $Offset.SetAttribute('x', [string][int][Math]::Round($Box[0] * 914400))
                $Offset.SetAttribute('y', [string][int][Math]::Round($Box[1] * 914400))
                $Extent.SetAttribute('cx', [string][int][Math]::Round($Box[2] * 914400))
                $Extent.SetAttribute('cy', [string][int][Math]::Round($Box[3] * 914400))
                $Parts[$Name] = Get-XmlBytes $TextDocument
            }
        }
        elseif ($Slide.layout -ne 'baseline') { throw "Unsupported slide layout: $($Slide.layout)" }
        if ($Slide.index_links) {
            $Linked = Add-IndexLinks $Archive $Parts $Slide $PartNumber
            $Parts[$Name] = $Linked.slide
            $Parts["ppt/slides/_rels/slide$PartNumber.xml.rels"] = $Linked.rels
        }
        if ($Slide.drop_ids -or $Slide.drop_navigation) {
            if ($Slide.layout -notin @('native', 'text')) { throw 'Only native or text pages may drop template shapes' }
            $Parts[$Name] = Remove-TemplateShapes $Parts[$Name] $Slide
        }
        if ($PartNumber -eq 6) {
            $Summary = @(Get-AzureCostSummaryElements $Definition)
            if ($Summary.Count) { $Parts[$Name] = Set-TargetedPart $Archive $Name @() $Summary $PartNumber }
        }
        if ($CostStatusRevision -and $PartNumber -in @(21, 52)) {
            if ($Slide.layout -cne 'baseline' -or $Slide.images) {
                throw 'Protected cost-status pages must retain their complete baseline layouts'
            }
            $Parts[$Name] = Set-TargetedPart $Archive $Name @(Get-CostStatusReplacements $PartNumber) @() $Slide.number
        }
        if ($Definition.insertion -and $PartNumber -ge 27 -and ($PartNumber -le 54 -or $PartNumber -eq 56)) {
            $Bytes = if ($Parts.ContainsKey($Name)) { $Parts[$Name] } else { Get-PartBytes $Archive $Name }
            $Parts[$Name] = Update-VisibleNavigation $Bytes $PartNumber $Definition
        }
        $Before = Get-SlideInventory $Archive $TemplateNumber
        $Text = $Slide.notes
        if ($Slide.revised_notes) { $Text = @($Slide.revised_notes) -join "`n" }
        $Text = Update-NavigationNote $Text
        $Text = Update-CostStatusNote $Text $PartNumber $CostStatusRevision
        if ($Before.notes -ceq $Text -and -not $Definition.insertion) { continue }
        $Timing = @([regex]::Matches($Before.notes, '(?m)^TIMING:.*$') | ForEach-Object Value)
        $NewTiming = @([regex]::Matches($Text, '(?m)^TIMING:.*$') | ForEach-Object Value)
        if ($PartNumber -lt 55) {
            if (-not $NewTiming.Count -and $Timing.Count) { $Text += "`n" + ($Timing -join "`n") }
            elseif (($Timing -join "`n") -cne ($NewTiming -join "`n")) { throw "Timing changed on slide $($Slide.number)" }
        }
        $Text = Update-RouteNote $Text $PartNumber $Definition
        $Text = Update-AzureCostSummaryNote $Text $PartNumber $Definition
        if ($Definition.presentation_route -and -not $Definition.notes_clock_revision -and $PartNumber -notin @(6, 11, 21, 32, 36, 52)) {
            $Step = @($Definition.presentation_route.steps | Where-Object code -CEQ $Slide.code)
            if ($Step.Count) { $Text += "`nDEMO-FIRST PITCH: $($Step[0].seconds) seconds. SAY: $($Step[0].say)" }
        }
        $Text = Update-PitchNotes $Text $PartNumber $Definition
        $NoteName = "ppt/notesSlides/notesSlide$PartNumber.xml"
        $Document = Get-PartDocument $Archive "ppt/notesSlides/notesSlide$TemplateNumber.xml"
        $Namespaces = Get-Namespaces $Document
        $Body = $Document.SelectSingleNode("//p:sp[p:nvSpPr/p:nvPr/p:ph[@type='body']]/p:txBody", $Namespaces)
        foreach ($Paragraph in @($Body.SelectNodes('a:p', $Namespaces))) { [void]$Body.RemoveChild($Paragraph) }
        foreach ($Line in $Text -split "`n") { Add-TextParagraph $Document $Body $Line 12 '000000' }
        $Parts[$NoteName] = Get-XmlBytes $Document
    }
    $Catalog = Get-Content -LiteralPath (Resolve-LocalInput $Root $Definition.assets) -Raw | ConvertFrom-Json
    $TemplateMedia = @($Archive.Entries.FullName | Where-Object { $_ -like 'ppt/media/*' } | Sort-Object)
    $InputMedia = @($Catalog.media.part | Sort-Object)
    if ($InputMedia.Count -ne @($InputMedia | Select-Object -Unique).Count -or
        @(Compare-Object $TemplateMedia $InputMedia).Count) { throw 'Asset catalog must cover every template media member exactly once' }
    foreach ($Asset in $Catalog.media) {
        $Path = Resolve-LocalInput $Root $Asset.path
        $Bytes = [IO.File]::ReadAllBytes($Path)
        if ((Get-ByteHash $Bytes) -cne $Asset.sha256) { throw "Asset SHA256 mismatch: $($Asset.path)" }
        $Usage = @(Get-MediaUsage $Archive $Asset.part)
        if (($Usage -join ',') -cne (@($Asset.slides) -join ',')) { throw "Asset usage mismatch: $($Asset.part)" }
        $Parts[$Asset.part] = $Bytes
    }
    $Additional = @($Catalog.additional_media | Where-Object { $_ })
    if (@($Additional.id | Select-Object -Unique).Count -ne $Additional.Count -or
        @($Additional.part | Select-Object -Unique).Count -ne $Additional.Count) { throw 'Duplicate additional-media identity' }
    foreach ($Asset in $Additional) {
        if ($Asset.id -cnotmatch '^[a-z][a-z0-9-]*$' -or $Asset.part -cnotmatch '^ppt/media/(roadmap|journey|persona|icon)-[a-z0-9-]+\.png$' -or
            $Archive.GetEntry($Asset.part)) { throw 'Invalid or colliding additional-media part' }
        $Bytes = [IO.File]::ReadAllBytes((Resolve-LocalInput $Root $Asset.path))
        if ((Get-ByteHash $Bytes) -cne $Asset.sha256) { throw "Additional media hash mismatch: $($Asset.id)" }
        if ($Asset.source_svg) {
            $VectorBytes = [IO.File]::ReadAllBytes((Resolve-LocalInput $Root $Asset.source_svg))
            if ((Get-ByteHash $VectorBytes) -cne $Asset.source_sha256) { throw "Original SVG hash mismatch: $($Asset.id)" }
        }
        if ($Asset.source_native) {
            $NativeBytes = [IO.File]::ReadAllBytes((Resolve-LocalInput $Root $Asset.source_native))
            if ((Get-ByteHash $NativeBytes) -cne $Asset.source_native_sha256) { throw "Editable diagram hash mismatch: $($Asset.id)" }
        }
        $Parts[$Asset.part] = $Bytes
    }
    foreach ($Slide in $Definition.slides | Where-Object { $_.images }) {
        $PartNumber = Get-DeckPartNumber $Slide
        $Name = "ppt/slides/slide$PartNumber.xml"
        $Document = Get-PartDocument $Archive "ppt/slides/slide$(Get-DeckTemplateNumber $Slide).xml"
        if ($Parts.ContainsKey($Name)) { $Document.LoadXml([Text.Encoding]::UTF8.GetString($Parts[$Name])) }
        $RelationshipName = "ppt/slides/_rels/slide$PartNumber.xml.rels"
        $Relationships = Get-PartDocument $Archive "ppt/slides/_rels/slide$(Get-DeckTemplateNumber $Slide).xml.rels"
        if ($Parts.ContainsKey($RelationshipName)) { $Relationships.LoadXml([Text.Encoding]::UTF8.GetString($Parts[$RelationshipName])) }
        Add-DeckImage $Document $Relationships $Slide.images $Additional $Slide.number
        $Parts[$Name] = Get-XmlBytes $Document
        $Parts[$RelationshipName] = Get-XmlBytes $Relationships
    }
    foreach ($Slide in $Definition.slides) {
        $Name = "ppt/slides/slide$(Get-DeckPartNumber $Slide).xml"
        $Bytes = Get-PartBytes $Archive "ppt/slides/slide$(Get-DeckTemplateNumber $Slide).xml"
        if ($Parts.ContainsKey($Name)) { $Bytes = $Parts[$Name] }
        $Parts[$Name] = Update-AudienceCopy $Bytes $Definition
    }
    return ,$Parts
}

function Add-DeckImage {
    param([xml]$Document, [xml]$Relationships, $Images, $Assets, [int]$SlideNumber)
    $Namespaces = Get-Namespaces $Document
    $Tree = $Document.SelectSingleNode('/p:sld/p:cSld/p:spTree', $Namespaces)
    $Id = [Math]::Max(2000000, ([int]($Tree.SelectNodes('.//p:cNvPr', $Namespaces) | ForEach-Object { [int]$_.id } | Measure-Object -Maximum).Maximum) + 1)
    $RelationshipNamespace = 'http://schemas.openxmlformats.org/package/2006/relationships'
    foreach ($Image in $Images) {
        $Matches = @($Assets | Where-Object id -CEQ $Image.asset)
        if ($Matches.Count -ne 1 -or $SlideNumber -notin @($Matches[0].slides)) { throw 'Image is not in the approved asset/slide mapping' }
        $Asset = $Matches[0]
        $Box = @($Image.box)
        if ($Box.Count -ne 4 -or $Box[0] -lt 0.5 -or $Box[1] -lt 0.5 -or $Box[2] -le 0 -or $Box[3] -le 0 -or
            $Box[0] + $Box[2] -gt 12.834 -or $Box[1] + $Box[3] -gt 7.0 -or -not $Image.alt) { throw 'Image bounds or alternative text invalid' }
        if ($Asset.pixel_width -le 0 -or $Asset.pixel_height -le 0) { throw 'Image aspect ratio unavailable' }
        $Scale = [Math]::Min($Box[2] / $Asset.pixel_width, $Box[3] / $Asset.pixel_height)
        $Width = $Asset.pixel_width * $Scale
        $Height = $Asset.pixel_height * $Scale
        $Left = $Box[0] + ($Box[2] - $Width) / 2
        $Top = $Box[1] + ($Box[3] - $Height) / 2
        $RelationshipId = 'rIdRoadmap' + $Id
        if ($Relationships.DocumentElement.ChildNodes | Where-Object Id -CEQ $RelationshipId) { throw 'Image relationship collision' }
        $Relationship = $Relationships.CreateElement('Relationship', $RelationshipNamespace)
        $Relationship.SetAttribute('Id', $RelationshipId)
        $Relationship.SetAttribute('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
        $Relationship.SetAttribute('Target', '../media/' + [IO.Path]::GetFileName($Asset.part))
        [void]$Relationships.DocumentElement.AppendChild($Relationship)
        $Fragment = [xml]'<p:pic xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><p:nvPicPr><p:cNvPr id="1" name="Roadmap image"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="image"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="1" cy="1"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:ln><a:noFill/></a:ln></p:spPr></p:pic>'
        $Picture = $Document.ImportNode($Fragment.DocumentElement, $true)
        $Properties = $Picture.SelectSingleNode('p:nvPicPr/p:cNvPr', $Namespaces)
        $Properties.SetAttribute('id', [string]$Id)
        $Properties.SetAttribute('name', $(if ($Asset.part -match '^ppt/media/(persona|icon)-') { "Story-$SlideNumber-pic-$($Asset.id)" } else { "Roadmap-$SlideNumber-$($Asset.id)" }))
        $Properties.SetAttribute('descr', [string]$Image.alt)
        if ($Image.geometry) {
            if ($Image.geometry -cne 'ellipse') { throw 'Image geometry must be ellipse' }
            $Picture.SelectSingleNode('p:spPr/a:prstGeom', $Namespaces).SetAttribute('prst', 'ellipse')
        }
        [void]$Picture.SelectSingleNode('p:blipFill/a:blip', $Namespaces).SetAttribute('embed', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', $RelationshipId)
        $Offset = $Picture.SelectSingleNode('p:spPr/a:xfrm/a:off', $Namespaces)
        $Extent = $Picture.SelectSingleNode('p:spPr/a:xfrm/a:ext', $Namespaces)
        $Offset.SetAttribute('x', [string][int][Math]::Round($Left * 914400))
        $Offset.SetAttribute('y', [string][int][Math]::Round($Top * 914400))
        $Extent.SetAttribute('cx', [string][int][Math]::Round($Width * 914400))
        $Extent.SetAttribute('cy', [string][int][Math]::Round($Height * 914400))
        [void]$Tree.AppendChild($Picture)
        $Id++
    }
}

function Test-DeckCandidate {
    param($BaselineArchive, [string]$CandidatePath, $Parts, $Definition)
    $Candidate = [IO.Compression.ZipFile]::OpenRead($CandidatePath)
    try {
        $Names = @($BaselineArchive.Entries.FullName | Sort-Object)
        $Added = @($Parts.Keys | Where-Object { -not $BaselineArchive.GetEntry($_) } | Sort-Object)
        $ExpectedNames = @($Names + $Added | Sort-Object)
        $OtherNames = @($Candidate.Entries.FullName | Sort-Object)
        if ($ExpectedNames.Count -ne $OtherNames.Count -or @($OtherNames | Select-Object -Unique).Count -ne $OtherNames.Count -or
            @(Compare-Object $ExpectedNames $OtherNames).Count) { throw 'Package member set differs from explicit baseline and declared inputs' }
        $AllowedAdded = @(Get-Content -LiteralPath (Resolve-LocalInput $SourceRoot $Definition.assets) -Raw | ConvertFrom-Json).additional_media.part
        if ($Definition.insertion) {
            $AllowedAdded += @('ppt/slides/slide55.xml', 'ppt/slides/_rels/slide55.xml.rels',
                'ppt/notesSlides/notesSlide55.xml', 'ppt/notesSlides/_rels/notesSlide55.xml.rels')
        }
        if ($Definition.schema_version -eq 3) {
            foreach ($Appended in 56..$Definition.slide_count) {
                $AllowedAdded += @("ppt/slides/slide$Appended.xml", "ppt/slides/_rels/slide$Appended.xml.rels",
                    "ppt/notesSlides/notesSlide$Appended.xml", "ppt/notesSlides/_rels/notesSlide$Appended.xml.rels")
            }
        }
        if (($Added -join "`n") -cne (@($AllowedAdded | Sort-Object) -join "`n")) { throw 'Undeclared added package member' }
        $Changed = @()
        foreach ($Name in $ExpectedNames) {
            $Original = $null
            if ($BaselineArchive.GetEntry($Name)) { $Original = Get-PartBytes $BaselineArchive $Name }
            $Expected = $Original
            if ($Parts.ContainsKey($Name)) { $Expected = $Parts[$Name] }
            $Actual = Get-PartBytes $Candidate $Name
            if ((Get-ByteHash $Expected) -cne (Get-ByteHash $Actual)) { throw "Candidate content mismatch: $Name" }
            if ($null -eq $Original -or (Get-ByteHash $Original) -cne (Get-ByteHash $Actual)) { $Changed += $Name }
        }
        $Actions = 0
        $BaselineActions = 0
        foreach ($Slide in $Definition.slides) {
            $PartNumber = Get-DeckPartNumber $Slide
            $TemplateNumber = Get-DeckTemplateNumber $Slide
            $Before = Get-SlideInventory $BaselineArchive $TemplateNumber
            $After = Get-SlideInventory $Candidate $PartNumber
            if (-not $After.notes.Trim()) { throw "Empty notes on slide $($Slide.number)" }
            $BeforeTiming = @([regex]::Matches($Before.notes, '(?m)^TIMING:.*$') | ForEach-Object Value)
            $AfterTiming = @([regex]::Matches($After.notes, '(?m)^TIMING:.*$') | ForEach-Object Value)
            if ($Definition.notes_clock_revision) {
                $Clocks = @([regex]::Matches($After.notes, '(?m)^PITCH CLOCK:.*$'))
                $SpokenUsd = @($After.notes -split "`n" | Where-Object { $_ -match '^(?:SAY\b|PITCH CLOCK:|SHORT ANSWER\b)' -and $_ -match '\bUSD\b|\bUS cents\b' }).Count
                if ($Clocks.Count -ne 1 -or $After.notes -match 'narration clock|CURRENT ROUTE TIMING|(?m)^TIMING:|DEMO-FIRST PITCH' -or $SpokenUsd) {
                    throw "Notes must carry one pitch clock and GBP in spoken lines on slide $($Slide.number)"
                }
            } elseif ($PartNumber -lt 55 -and ($BeforeTiming -join "`n") -cne ($AfterTiming -join "`n")) { throw 'Timing preservation failed' }
            if ($Slide.drop_ids -or $Slide.drop_navigation) {
                $BeforeActions = @($Before.shapes | ForEach-Object { foreach ($Action in $_.actions) { $Action } })
                $AfterActions = @($After.shapes | ForEach-Object { foreach ($Action in $_.actions) { $Action } } | Where-Object { $_ -notmatch 'rIdJump' })
                if (@($AfterActions | Where-Object { $_ -notin $BeforeActions }).Count) { throw "Dropped-chip page gained navigation: slide $($Slide.number)" }
            } elseif (($Before.shapes.actions -join "`n") -cne ($After.shapes.actions -join "`n")) { throw 'Native navigation changed' }
            $Document = Get-PartDocument $Candidate "ppt/slides/slide$PartNumber.xml"
            $Ids = @($Document.SelectNodes('//p:cNvPr', (Get-Namespaces $Document)) | ForEach-Object id)
            if (@($Ids | Select-Object -Unique).Count -ne $Ids.Count) { throw 'Duplicate native shape IDs' }
            $SlideActions = @($Document.SelectNodes('//*[@action]')).Count
            $Actions += $SlideActions
            $BaselineDocument = Get-PartDocument $BaselineArchive "ppt/slides/slide$TemplateNumber.xml"
            if ($Slide.drop_ids -or $Slide.drop_navigation) { $BaselineActions += $SlideActions }
            else { $BaselineActions += @($BaselineDocument.SelectNodes('//*[@action]')).Count }
        }
        if ($Actions -ne $BaselineActions) { throw 'Native action count differs from the pinned current template' }
        $Presentation = Get-PartDocument $Candidate 'ppt/presentation.xml'
        $Namespaces = Get-Namespaces $Presentation
        $Relationships = Get-PartDocument $Candidate 'ppt/_rels/presentation.xml.rels'
        $Order = @($Presentation.SelectNodes('/p:presentation/p:sldIdLst/p:sldId', $Namespaces) | ForEach-Object {
            $Id = $_.GetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
            @($Relationships.DocumentElement.ChildNodes | Where-Object Id -CEQ $Id)[0].Target
        })
        $ExpectedOrder = @($Definition.slides | ForEach-Object { "slides/slide$(Get-DeckPartNumber $_).xml" })
        if (($Order -join ',') -cne ($ExpectedOrder -join ',')) { throw 'Physical presentation order differs from manifest' }
        if ($Definition.presentation_route) {
            $Routes = @()
            if ($Definition.appendix_route) { $Routes += $Definition.appendix_route }
            $Shows = @($Presentation.SelectNodes('/p:presentation/p:custShowLst/p:custShow', $Namespaces))
            if ($Shows.Count -ne $Routes.Count) { throw 'Custom show count differs from source routes' }
            for ($Index = 0; $Index -lt $Routes.Count; $Index++) {
                if ($Shows[$Index].name -cne $Routes[$Index].name -or $Shows[$Index].id -cne [string]$Index) {
                    throw 'Custom show identity differs from source'
                }
                $ActualRoute = @($Shows[$Index].SelectNodes('p:sldLst/p:sld', $Namespaces) | ForEach-Object {
                    $Ref = $_.GetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
                    @($Relationships.DocumentElement.ChildNodes | Where-Object Id -CEQ $Ref)[0].Target
                })
                $ExpectedRoute = @($Routes[$Index].steps | ForEach-Object {
                    $Spec = @($Definition.slides | Where-Object code -CEQ $_.code)[0]
                    "slides/slide$(Get-DeckPartNumber $Spec).xml"
                })
                if (($ActualRoute -join ',') -cne ($ExpectedRoute -join ',')) { throw 'Custom show differs from source route' }
            }
            $Properties = Get-PartDocument $Candidate 'ppt/presProps.xml'
            if (-not $Properties.SelectSingleNode('//p:showPr/p:sldAll', (Get-Namespaces $Properties))) {
                throw 'The default slide show must play every slide in physical order'
            }
            $Namespaces.AddNamespace('p14', 'http://schemas.microsoft.com/office/powerpoint/2010/main')
            $ExpectedSections = @()
            foreach ($Slide in $Definition.slides) {
                $Start = @($Definition.sections | Where-Object { [int]$_.first_part -eq (Get-DeckPartNumber $Slide) })
                if ($Start.Count) { $ExpectedSections += "$($Start[0].name):" }
                $ExpectedSections[-1] += "slides/slide$(Get-DeckPartNumber $Slide).xml,"
            }
            $ActualSections = @()
            $ListNodes = @($Presentation.SelectNodes('/p:presentation/p:sldIdLst/p:sldId', $Namespaces))
            foreach ($SectionNode in @($Presentation.SelectNodes('//p14:section', $Namespaces))) {
                $Entry = "$($SectionNode.GetAttribute('name')):"
                foreach ($SectionSlide in @($SectionNode.SelectNodes('p14:sldIdLst/p14:sldId', $Namespaces))) {
                    $SlideId = $SectionSlide.GetAttribute('id')
                    $ListNode = @($ListNodes | Where-Object { $_.GetAttribute('id') -ceq $SlideId })[0]
                    $RelationshipId = $ListNode.GetAttribute('id', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships')
                    $Entry += "$(@($Relationships.DocumentElement.ChildNodes | Where-Object Id -CEQ $RelationshipId)[0].Target),"
                }
                $ActualSections += $Entry
            }
            if (($ActualSections -join "`n") -cne ($ExpectedSections -join "`n")) { throw 'Deck sections differ from the manifest' }
        }
        $CostNavigationUpdates = @()
        $CostStatusUpdates = @()
        $CostLabelUpdates = @()
        $CostSummaryUpdates = @()
        $CostStatusRevision = Test-CostStatusRevision $Definition
        foreach ($Number in @(6, 11, 21, 32, 36, 52)) {
            $CostResult = Assert-CostSlide $BaselineArchive $Candidate $Number $CostStatusRevision $Definition
            $Physical = $Number
            if ($Definition.insertion) { $Physical = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq $Number })[0].number }
            if ($CostResult.status_updated) { $CostStatusUpdates += $Physical }
            if ($CostResult.azure_summary_added) { $CostSummaryUpdates += $Physical }
            if ($CostResult.navigation_labels_updated) { $CostLabelUpdates += $Physical }
            if ($CostResult.notes_updated -and $Physical -notin $CostStatusUpdates) { $CostNavigationUpdates += $Physical }
        }
        $Catalog = Get-Content -LiteralPath (Resolve-LocalInput $SourceRoot $Definition.assets) -Raw | ConvertFrom-Json
        foreach ($Asset in $Catalog.additional_media) {
            $ActualUsage = @(Get-MediaUsage $Candidate $Asset.part $Definition | Sort-Object -Unique)
            if (($ActualUsage -join ',') -cne (@($Asset.slides | Sort-Object -Unique) -join ',')) { throw "Additional media usage mismatch: $($Asset.id)" }
        }
        return [ordered]@{
            status = 'pass'; slides = $Definition.slide_count; nonempty_notes = $Definition.slide_count; navigation_actions = $Actions
            package_members = $ExpectedNames.Count; baseline_members = $Names.Count
            added_media_parts = @($Added | Where-Object { $_ -like 'ppt/media/*' })
            added_slide_parts = @($Added | Where-Object { $_ -notlike 'ppt/media/*' })
            changed_members = $Changed; timing_preserved = (-not $Definition.notes_clock_revision); single_pitch_clock = [bool]$Definition.notes_clock_revision
            baseline_mapping_preserved = $true; physical_slide_order_verified = $true
            inserted_main_slide = $(if ($Definition.insertion) { 13 } else { $null })
            narration_seconds = $(if ($Definition.presentation_route) { $Definition.presentation_route.slot_seconds - $Definition.presentation_route.reserve_seconds } elseif ($Definition.insertion) { 1470 } else { 1425 })
            presentation_route = $Definition.presentation_route
            native_navigation_preserved = $true; six_cost_slide_bytes_preserved = ($CostStatusUpdates.Count -eq 0 -and $CostLabelUpdates.Count -eq 0 -and $CostSummaryUpdates.Count -eq 0)
            approved_additive_azure_summary_pages = $CostSummaryUpdates
            cost_financial_evidence_preserved = $true; approved_cost_status_updates = $CostStatusUpdates
            cost_navigation_label_updates = $CostLabelUpdates
            cost_note_calculations_preserved = $true; cost_note_navigation_and_route_updates = $CostNavigationUpdates
            full_manifest_and_media_verified = $true; candidate_sha256 = (Get-FileHash $CandidatePath -Algorithm SHA256).Hash.ToLowerInvariant()
        }
    } finally { $Candidate.Dispose() }
}

function Export-NativeDeck {
    param([string]$CandidatePath, [string]$Output, $Definition, $Report)
    if ($env:OS -ne 'Windows_NT') { throw 'Render requires native Windows PowerPoint COM' }
    $Native = Join-Path $Output 'native'
    [void][IO.Directory]::CreateDirectory($Native)
    $Application = $null
    $Presentation = $null
    $Bounds = @()
    try {
        $Application = New-Object -ComObject PowerPoint.Application
        $InitialPresentations = $Application.Presentations.Count
        $Presentation = $Application.Presentations.Open($CandidatePath, -1, 0, 0)
        if ($Presentation.Slides.Count -ne $Definition.slide_count) { throw 'Native PowerPoint slide count differs from manifest' }
        foreach ($Slide in $Presentation.Slides) {
            $Slide.Export((Join-Path $Native ('slide-{0:D3}.png' -f $Slide.SlideIndex)), 'PNG', 1600, 900)
            $Spec = $Definition.slides[$Slide.SlideIndex - 1]
            foreach ($Shape in $Slide.Shapes) {
                if (-not $Shape.HasTextFrame -or -not $Shape.TextFrame2.HasText) { continue }
                $Frame = $Shape.TextFrame2
                $Range = $Frame.TextRange
                $AvailableHeight = $Shape.Height - $Frame.MarginTop - $Frame.MarginBottom
                $AvailableWidth = $Shape.Width - $Frame.MarginLeft - $Frame.MarginRight
                $Bounds += [ordered]@{
                    slide = $Slide.SlideIndex; name = $Shape.Name; text = $Range.Text
                    bound_height = $Range.BoundHeight; available_height = $AvailableHeight
                    bound_width = $Range.BoundWidth; available_width = $AvailableWidth
                    overflow = ($Range.BoundHeight -gt $AvailableHeight + 0.75 -or $Range.BoundWidth -gt $AvailableWidth + 0.75)
                    revised = (($Spec.layout -eq 'native' -and ($Shape.Name.StartsWith('Story-') -or $Shape.Id -in @($Spec.headers.id))) -or
                        ($Spec.layout -eq 'text' -and $Shape.Id -in @($Spec.replacements.id)))
                }
                [void][Runtime.InteropServices.Marshal]::ReleaseComObject($Range)
                [void][Runtime.InteropServices.Marshal]::ReleaseComObject($Frame)
            }
        }
        $Pdf = Join-Path $Output 'zava-forward-cowork-v2-draft.pdf'
        $Presentation.SaveAs($Pdf, 32)
        [ordered]@{
            renderer = "Microsoft PowerPoint $($Application.Version) COM"; native_slides = $Definition.slide_count
            candidate_sha256 = $Report.candidate_sha256
            pdf_sha256 = (Get-FileHash $Pdf -Algorithm SHA256).Hash.ToLowerInvariant()
            revised_text_overflow_count = @($Bounds | Where-Object { $_.revised -and $_.overflow }).Count
            inherited_text_bound_warnings = @($Bounds | Where-Object { -not $_.revised -and $_.overflow }).Count
            bounds = $Bounds; human_acceptance = $false
        } | ConvertTo-Json -Depth 12 | Set-Content (Join-Path $Output 'native-render.json') -Encoding utf8NoBOM
        Write-Output "Native PowerPoint rendered all $($Definition.slide_count) slides and PDF to $Output."
    } finally {
        if ($Presentation) { $Presentation.Close(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($Presentation) }
        if ($Application) {
            if ($InitialPresentations -eq 0 -and $Application.Presentations.Count -eq 0) { $Application.Quit() }
            [void][Runtime.InteropServices.Marshal]::ReleaseComObject($Application)
        }
    }
}

function Export-PitchMaterials {
    param([string]$CandidatePath, [string]$Output, $Definition, $Report)
    $ContentDate = '2026-10-29'
    if ($Definition.content_date) { $ContentDate = [string]$Definition.content_date }
    $Pitch = Join-Path $Output 'pitch'
    [void][IO.Directory]::CreateDirectory($Pitch)
    $Archive = [IO.Compression.ZipFile]::OpenRead($CandidatePath)
    try {
        foreach ($Kind in @('main', 'answers')) {
            $Title = 'Current Capstone Speaker Notes'
            $Name = 'speaker-script.md'
            $Index = @($Definition.slides | Where-Object code -CEQ 'QX')[0].number
            $Numbers = 1..($Index - 1)
            if ($Kind -eq 'answers') { $Title = 'Current Capstone Question Bank'; $Name = 'questions-and-answers.md'; $Numbers = ($Index + 1)..$Definition.slide_count }
            $TimingAuthority = 'Original TIMING windows are operative; build variants share one narration slot.'
            if ($Definition.insertion) {
                $TimingAuthority = 'CURRENT ROUTE TIMING is operative where present; original TIMING windows are preserved baseline provenance. The added architecture has its own 45-second slot.'
            }
            $Lines = @(
                '---', "title: $Title"
                "description: Generated from the current $($Definition.slide_count)-slide source; preparation, not a rehearsal transcript"
                "ms.date: $ContentDate", 'ms.topic: reference', '---', ''
                '## Authority', ''
                'Generated by tools/capstone/Invoke-Capstone.ps1 from the current deck. Edit the source manifest, not this generated copy.'
                "Candidate SHA-256: ``$($Report.candidate_sha256)``.", ''
                'These are reference notes, including evidence and caveats, not a claim that every paragraph fits the spoken slot.'
                'Build variants share their stated narration slot. Native buttons use the retained fixed slide-jump links, not dynamic caller return.'
                $TimingAuthority
                'No rehearsal, audience acceptance, live demo, spending authority or fresh rubric score is established.', ''
            )
            foreach ($Number in $Numbers) {
                $Spec = $Definition.slides[$Number - 1]
                $Inventory = Get-SlideInventory $Archive (Get-DeckPartNumber $Spec)
                $Lines += @("## Page $Number / $($Spec.code)", '', $Spec.title, '', $Inventory.notes, '')
            }
            if ($Kind -eq 'main' -and $Definition.presentation_route) {
                $Route = $Definition.presentation_route
                $Prepared = [int]$Route.slot_seconds - [int]$Route.reserve_seconds
                $PreparedClock = '{0:00}:{1:00}' -f [Math]::Floor($Prepared / 60), ($Prepared % 60)
                $ReserveClock = '{0}:{1:00}' -f [Math]::Floor($Route.reserve_seconds / 60), ($Route.reserve_seconds % 60)
                $SlotClock = '{0:00}:{1:00}' -f [Math]::Floor($Route.slot_seconds / 60), ($Route.slot_seconds % 60)
                $PitchPages = @($Definition.slides | Where-Object code -CEQ $Route.steps[-1].code)[-1].number
                $Lines = @(
                    '---', 'title: Capstone pitch speaker script'
                    'description: Timed pitch with the complete demo runbook embedded; prepared, not rehearsed'
                    "ms.date: $ContentDate", 'ms.topic: how-to', '---', ''
                    '## Present this route', ''
                    "Present pages 1-$PitchPages in order: the deck's first $PitchPages pages are the pitch, then additional content, then the question index and appendix. The 1:50 demo follows the recommendation."
                    "Working allocation: $PreparedClock narration/demo, including a $($Route.buffer_seconds)-second delivery buffer, and $ReserveClock questions/discussion within $SlotClock. The panel interview is 40 minutes and the questions can start at any point."
                    'Jump directly between the timed pages. Use unspoken pages for questions, and return to the page you left. Preserve the final sponsor ask.'
                    'Only the SAY paragraphs are spoken. Actions, source notes and the embedded operational runbook are presenter aids.'
                    'Physical page order is the speaking order; the PDF holds the same sequence.'
                    $(if ($Definition.notes_clock_revision) { 'Every slide note carries one PITCH CLOCK line for this route; the earlier 23:45 and 24:30 narration plans are retired.' } else { 'The shorter route replaces the former 24:30 narration plan. Original slide TIMING lines are historical reference only.' })
                    "Candidate SHA-256: ``$($Report.candidate_sha256)``. No performed rehearsal or current live acceptance is claimed.", ''
                    '## Audience and decision', ''
                    'Lead with the legal trigger and money at stake, show who the product serves, compare options, then design, evidence and a recommendation, demonstrate the owned next action, and close on risks, cost and the decision.'
                    'Ask for two groups using the same workflow, one with AI and one without. The proposed scope, duration, GBP cost, threshold and date are for the panel to confirm or change.', ''
                    '## Timed speaking script', ''
                )
                $Runbook = [IO.File]::ReadAllText((Resolve-LocalInput $RepoRoot $Route.demo_source)).Replace("`r", '')
                $Runbook = [regex]::Replace($Runbook, '\A---\n.*?\n---\n', '', [Text.RegularExpressions.RegexOptions]::Singleline)
                $Runbook = [regex]::Replace($Runbook, '(\]\()(?![a-zA-Z][a-zA-Z0-9+.-]*:|#|/)([^)]+)(\))', {
                    param($Match)
                    $Target = $Match.Groups[2].Value
                    $Resolved = [IO.Path]::GetFullPath((Join-Path (Join-Path $RepoRoot 'docs/capstone/demo') $Target.Split('#')[0]))
                    $Relative = [IO.Path]::GetRelativePath((Join-Path $RepoRoot 'docs/capstone/pitch'), $Resolved).Replace('\', '/')
                    if ($Target.Contains('#')) { $Relative += '#' + $Target.Split('#', 2)[1] }
                    $Match.Groups[1].Value + $Relative + $Match.Groups[3].Value
                })
                $Hook = [regex]::Match($Runbook, '(?ms)^## Executive Hook\n(.*?)(?=^## |\z)')
                if (-not $Hook.Success) { throw 'The demo runbook must contain an Executive Hook section' }
                $Elapsed = 0
                for ($StepIndex = 0; $StepIndex -lt $Route.steps.Count; $StepIndex++) {
                    $Step = $Route.steps[$StepIndex]
                    $Spec = @($Definition.slides | Where-Object code -CEQ $Step.code)[0]
                    $End = $Elapsed + $Step.seconds
                    $Window = '{0:00}:{1:00}-{2:00}:{3:00}' -f [Math]::Floor($Elapsed / 60), ($Elapsed % 60), [Math]::Floor($End / 60), ($End % 60)
                    $Lines += @("### $Window | page $($Spec.number) / $($Spec.code)", '', $Spec.title.Trim(), '', "SAY: $($Step.say)", '')
                    if ($Step.action) { $Lines += @("ACTION: $($Step.action)", '') }
                    $Elapsed = $End
                    if ($Step.code -ceq $Route.demo_after) {
                        $Start = $Elapsed
                        $Elapsed += $Route.demo_seconds
                        $DemoWindow = '{0:00}:{1:00}-{2:00}:{3:00}' -f [Math]::Floor($Start / 60), ($Start % 60), [Math]::Floor($Elapsed / 60), ($Elapsed % 60)
                        $Next = @($Definition.slides | Where-Object code -CEQ $Route.steps[$StepIndex + 1].code)[0]
                        $Lines += @("### $DemoWindow | embedded 1:50 demo", '', 'Only SAY lines are spoken. Screen actions, readiness checks and recovery instructions are operator aids.', '', $Hook.Groups[1].Value.Trim(), '', "After the demo, return to page $($Next.number). Never enlarge a model allowance.", '')
                    }
                }
                if ($Route.buffer_seconds) {
                    $BufferStart = '{0:00}:{1:00}' -f [Math]::Floor($Elapsed / 60), ($Elapsed % 60)
                    $Lines += @("### $BufferStart-$PreparedClock | delivery buffer", '', 'No additional slides or prepared speech. Preserve the question reserve.', '')
                    $Elapsed += [int]$Route.buffer_seconds
                }
                if ($Elapsed -ne $Prepared) { throw 'Generated script timing differs from the route' }
                $Lines += @("### $PreparedClock-$SlotClock | questions and discussion", '')
                $ThankYou = $Definition.slides | Where-Object code -CEQ 'QA'
                if ($ThankYou) { $Lines += @("ACTION: Jump to page $($ThankYou.number) for questions. The question index is page $Index.", '') }
                $Lines += @('Let the question finish. Restate the concern, answer directly, then open one appendix or identify the missing evidence and its owner. Do not repeat the pitch.', '', '## Delivery cues', '', '* Stand still for the opening and final decision; look at the room rather than the screen.', '* In the demo, point to the evidence and next owner. Stop moving the cursor while speaking.', '* Slow down for costs and denominators. An unknown accepted-outcome count is a result to disclose, not a number to fill in.', '* Use one gesture along the architecture path. Answer a deeper question from the mechanism and its failure route.', '* Keep the resident choice and independent safety service explicit; dress for the executive setting without distracting from the product.', '', '## Embedded demo runbook', '')
                $Lines += @($Runbook.TrimEnd(), '', '## Q&A preparation', '', 'Let the challenge finish. Restate it before answering; distinguish known evidence from assumptions. If evidence is missing, name the check and accountable role.', '')
                foreach ($Question in $Route.qa_prep) {
                    $Lines += @("### $($Question.question)", '', "SAY: $($Question.answer)", '', "REFERENCE: $($Question.reference)", '')
                }
                $Lines += @('## Slide evidence and appendix access', '', 'Use the [question bank](./questions-and-answers.md) for deeper evidence and the [3 December change map and open decisions](../source/review-2026-12-03.md). Original notes remain in the PowerPoint and source manifest.')
                if ($Definition.appendix_route) {
                    $Extra = $Definition.appendix_route
                    $Lines += @('', '## Optional secondary story', '',
                        "Use the separate PowerPoint custom show `"$($Extra.name)`" only when the panel confirms six additional minutes. It is not part of the pitch or its question reserve. For one question, use only the relevant chapter and return deliberately to the interrupted page.", '')
                    $Elapsed = 0
                    foreach ($Step in $Extra.steps) {
                        $Spec = @($Definition.slides | Where-Object code -CEQ $Step.code)[0]
                        $End = $Elapsed + $Step.seconds
                        $Window = '{0:00}:{1:00}-{2:00}:{3:00}' -f [Math]::Floor($Elapsed / 60), ($Elapsed % 60), [Math]::Floor($End / 60), ($End % 60)
                        $Lines += @("### Optional $Window | page $($Spec.number) / $($Spec.code)", '',
                            $Spec.title.Trim(), '', "SAY: $($Step.say)", '')
                        $Elapsed = $End
                    }
                }
            }
            $Content = ($Lines -join "`n").Replace("`r", '')
            $Content = [regex]::Replace($Content, '(?m)[ \t]+$', '')
            [IO.File]::WriteAllText((Join-Path $Pitch $Name), $Content.TrimEnd() + "`n", [Text.UTF8Encoding]::new($false))
        }
    } finally { $Archive.Dispose() }
}

if ($MyInvocation.InvocationName -ne '.') {
    $RequestedAction = $Action
    $RepoRoot = (Resolve-Path -LiteralPath $RepoRoot).ProviderPath
    $OutputDir = [IO.Path]::GetFullPath($OutputDir)
    $Prefix = $RepoRoot.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar
    if ($OutputDir -eq $RepoRoot -or $OutputDir.StartsWith($Prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'OutputDir must be external' }
    $Ancestor = $OutputDir
    while ($Ancestor) {
        if (Test-Path -LiteralPath $Ancestor) {
            $Item = Get-Item -LiteralPath $Ancestor -Force
            if (-not $Item.PSIsContainer -or ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'OutputDir must not traverse links' }
        }
        $Ancestor = [IO.Path]::GetDirectoryName($Ancestor)
    }
    . (Join-Path $PSScriptRoot '../cowork-native-recovery/Invoke-StoryReview.ps1') -RepoRoot $RepoRoot -OutputDir $OutputDir
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $SourceRoot = Join-Path $RepoRoot 'docs/capstone/source'
    $TemplatePath = Resolve-LocalInput $SourceRoot 'baseline.pptx'
    [void][IO.Directory]::CreateDirectory($OutputDir)
    if ($RequestedAction -eq 'ExportSource') { Export-AuthoringSource $TemplatePath $OutputDir; return }
    $Definition = Get-Content -LiteralPath (Resolve-LocalInput $SourceRoot 'slides.json') -Raw | ConvertFrom-Json
    Assert-DeckDefinition $Definition
    if ((Get-FileHash $TemplatePath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Definition.baseline_sha256) { throw 'Pinned template SHA256 mismatch' }
    $BaselineArchive = [IO.Compression.ZipFile]::OpenRead($TemplatePath)
    $CandidatePath = Join-Path $OutputDir 'zava-forward-cowork-v2-draft.pptx'
    try {
        $Parts = Get-DeckRevision $BaselineArchive $Definition $SourceRoot
        if ($RequestedAction -eq 'Build') {
            $Destination = [IO.Compression.ZipFile]::Open($CandidatePath, [IO.Compression.ZipArchiveMode]::Create)
            try {
                foreach ($Entry in $BaselineArchive.Entries) {
                    $NewEntry = $Destination.CreateEntry($Entry.FullName, [IO.Compression.CompressionLevel]::Optimal)
                    $NewEntry.LastWriteTime = $Entry.LastWriteTime
                    $NewEntry.ExternalAttributes = $Entry.ExternalAttributes
                    $Bytes = Get-PartBytes $BaselineArchive $Entry.FullName
                    if ($Parts.ContainsKey($Entry.FullName)) { $Bytes = $Parts[$Entry.FullName] }
                    $Stream = $NewEntry.Open()
                    try { $Stream.Write($Bytes, 0, $Bytes.Length) } finally { $Stream.Dispose() }
                }
                foreach ($Name in $Parts.Keys | Where-Object { -not $BaselineArchive.GetEntry($_) } | Sort-Object) {
                    $Entry = $Destination.CreateEntry($Name, [IO.Compression.CompressionLevel]::Optimal)
                    $Entry.LastWriteTime = [DateTimeOffset]::Parse('2026-10-30T00:00:00Z')
                    $Stream = $Entry.Open()
                    try { $Stream.Write($Parts[$Name], 0, $Parts[$Name].Length) } finally { $Stream.Dispose() }
                }
            } finally { $Destination.Dispose() }
        }
        $Report = Test-DeckCandidate $BaselineArchive $CandidatePath $Parts $Definition
        $Report.baseline_sha256 = $Definition.baseline_sha256
        $Report.source_hash_convention = 'SHA-256 of UTF-8 bytes with CRLF and CR normalized to LF; BOM and all other bytes preserved.'
        $Report.manifest_sha256 = Get-CanonicalSourceHash (Join-Path $SourceRoot 'slides.json')
        $Report.asset_catalog_sha256 = Get-CanonicalSourceHash (Join-Path $SourceRoot $Definition.assets)
        $Report.builder_sha256 = Get-CanonicalSourceHash $PSCommandPath
        $Report.native_helper_sha256 = Get-CanonicalSourceHash (Join-Path $PSScriptRoot '../cowork-native-recovery/Invoke-StoryReview.ps1')
        Export-PitchMaterials $CandidatePath $OutputDir $Definition $Report
        $Report | ConvertTo-Json -Depth 12 | Set-Content (Join-Path $OutputDir 'verification.json') -Encoding utf8NoBOM
        Write-Output "${RequestedAction}: $($Definition.slide_count) slides and notes; all assets, navigation, timing and protected cost evidence verified."
        Write-Output "Candidate: $CandidatePath"
        if ($RequestedAction -eq 'Render') { Export-NativeDeck $CandidatePath $OutputDir $Definition $Report }
    } finally { $BaselineArchive.Dispose() }
}