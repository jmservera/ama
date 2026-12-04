#!/usr/bin/env pwsh
# Copyright (c) Microsoft Corporation.
# SPDX-License-Identifier: MIT
#Requires -Version 7.4
<#
.SYNOPSIS
Verify the single source-template insertion, immutable mapping and fixed links.
.PARAMETER CandidatePath
Optional built candidate for package/section/navigation checks.
.PARAMETER RepoRoot
Repository containing the current manifest and native baseline.
#>
[CmdletBinding()]
param(
    [string]$CandidatePath,
    [string]$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).ProviderPath
)
$ErrorActionPreference = 'Stop'
. (Join-Path $RepoRoot 'tools/cowork-native-recovery/Invoke-StoryReview.ps1') -RepoRoot $RepoRoot -OutputDir ([IO.Path]::GetTempPath())
. (Join-Path $RepoRoot 'tools/capstone/Invoke-Capstone.ps1') -Action Verify -RepoRoot $RepoRoot -OutputDir ([IO.Path]::GetTempPath())
$Definition = Get-Content (Join-Path $RepoRoot 'docs/capstone/source/slides.json') -Raw | ConvertFrom-Json
Assert-DeckDefinition $Definition
if ($Definition.audience_copy_revision) {
    $Fixture = [Text.Encoding]::UTF8.GetBytes('<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:t>USD 465-1,421/month</a:t><a:t>GBP 1 = USD 1.3028</a:t><a:t>Azure SQL S3</a:t><a:t>USD 0.000002/token</a:t><a:t>Sources: E21</a:t></p:sld>')
    $Revised = [xml][Text.Encoding]::UTF8.GetString((Update-AudienceCopy $Fixture $Definition))
    $Actual = @($Revised.SelectNodes('//a:t', (Get-Namespaces $Revised)) | ForEach-Object InnerText)
    $Expected = @('GBP 356.92-1,090.73/month', 'GBP 1 = USD 1.3028', 'Azure SQL S3', 'GBP 0.00000154/token', 'Source details in speaker notes.')
    if (($Actual -join '|') -cne ($Expected -join '|')) { throw 'Audience currency/citation revision changed its declared meaning' }
    $Mutant = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
    $Mutant.audience_copy_revision = 'arbitrary'
    $Refused = $false
    try { Update-AudienceCopy $Fixture $Mutant | Out-Null } catch { $Refused = $true }
    if (-not $Refused) { throw 'Unknown audience revision was accepted' }
    Write-Output 'Audience-copy checks pass: GBP range/micro-price, unchanged exchange-rate units/SQL SKU, citation cleanup and unknown-revision refusal.'
}
if ($Definition.appendix_route) {
    foreach ($Mutation in @('name', 'duration', 'duplicate', 'code', 'missing-say', 'negative-seconds')) {
        $Mutant = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
        switch ($Mutation) {
            'name' { $Mutant.appendix_route.name = 'arbitrary' }
            'duration' { $Mutant.appendix_route.slot_seconds++ }
            'duplicate' { $Mutant.appendix_route.steps[1].code = $Mutant.appendix_route.steps[0].code }
            'code' { $Mutant.appendix_route.steps[0].code = 'S01' }
            'missing-say' { $Mutant.appendix_route.steps[0].say = '' }
            'negative-seconds' { $Mutant.appendix_route.steps[0].seconds = -1 }
        }
        $Refused = $false
        try { Assert-DeckDefinition $Mutant } catch { $Refused = $true }
        if (-not $Refused) { throw "Optional appendix mutation was not refused: $Mutation" }
    }
    Write-Output 'Optional appendix route passed with six malformed-route refusals.'
}
$Original = [IO.Compression.ZipFile]::OpenRead((Join-Path $RepoRoot 'docs/capstone/source/baseline.pptx'))
try {
    foreach ($Slide in $Definition.slides | Where-Object { $_.part_number -ne 55 -and $_.part_number -le 56 }) {
        if ($Slide.notes -cne (Get-SlideInventory $Original $Slide.baseline_number).notes) { throw 'Captured original notes changed' }
    }
    $Structural = Get-InsertionParts $Original $Definition
    $ExpectedParts = 6
    if ($Definition.schema_version -eq 3) { $ExpectedParts = 6 + 2 * ($Definition.slide_count - 55) }
    if ($Structural.Count -ne $ExpectedParts) { throw 'Insertion structural member allowlist changed' }
    if ($Definition.schema_version -eq 3) {
        $Legacy = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
        $Legacy.schema_version = 2
        $Legacy.slide_count = 55
        $Legacy.slides = @($Legacy.slides | Where-Object { [int]$_.part_number -le 55 } | Sort-Object { $Part = [int]$_.part_number; if ($Part -eq 55) { 12.5 } else { $Part } })
        foreach ($LegacyNumber in 1..$Legacy.slides.Count) { $Legacy.slides[$LegacyNumber - 1].number = $LegacyNumber }
        $Legacy.PSObject.Properties.Remove('presentation_route')
        Assert-DeckDefinition $Legacy
        if ((Get-InsertionParts $Original $Legacy).Count -ne 6) {
            throw 'Schema 2 insertion compatibility changed'
        }
    }
} finally { $Original.Dispose() }
foreach ($Mutation in @('template', 'count', 'mapping', 'asset', 'timing', 'note-timing', 'buffer')) {
    $Mutant = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
    switch ($Mutation) {
        'template' { $Mutant.insertion.template_slide = 11 }
        'count' { $Mutant.slide_count++ }
        'mapping' { @($Mutant.slides | Where-Object code -CEQ 'S12')[0].part_number = 14 }
        'asset' { @($Mutant.slides | Where-Object code -CEQ 'S11A')[0].images[0].asset = 'arbitrary' }
        'timing' { $Mutant.insertion.narration_seconds = 46 }
        'note-timing' { @($Mutant.slides | Where-Object code -CEQ 'S11A')[0].revised_notes[1] = 'TIMING: 99 s' }
        'buffer' { $Mutant.presentation_route.buffer_seconds = 40; $Mutant.presentation_route.slot_seconds = 920 }
    }
    $Refused = $false
    try { Assert-DeckDefinition $Mutant } catch { $Refused = $true }
    if (-not $Refused) { throw "Insertion mutation was not refused: $Mutation" }
}
function Get-PhysicalOf {
    param([int]$Part)
    return [string]@($Definition.slides | Where-Object { [int]$_.part_number -eq $Part })[0].number
}
$Qx = Get-PhysicalOf 27
$NavigationCases = @(
    @('B13/page40, index/page27 and fixed topic S19/page22 retain', "B13/page$(Get-PhysicalOf 40), index/page$Qx and fixed topic S19/page$(Get-PhysicalOf 22) retain"),
    @('NAVIGATION: B13/page 40; index 27; fixed Topic S19/page 22.', "NAVIGATION: B13/page $(Get-PhysicalOf 40); index $Qx; fixed Topic S19/page $(Get-PhysicalOf 22)."),
    @('index 27', "index $Qx"),
    @('index27', "index$Qx"),
    @('Index slide 27', "Index slide $Qx"),
    @('question index page 27', "question index page $Qx"),
    @('pages 23-24', "pages $(Get-PhysicalOf 23)-$(Get-PhysicalOf 24)"),
    @('Pages 1-22 and pages 25-26', "Pages 1-$(Get-PhysicalOf 22) and pages $(Get-PhysicalOf 25)-$(Get-PhysicalOf 26)"),
    @('pages 9/16', "pages $(Get-PhysicalOf 9)/$(Get-PhysicalOf 16)"),
    @('page 12, slide 12, index 12 and pages 5-12', "page $(Get-PhysicalOf 12), slide $(Get-PhysicalOf 12), index $(Get-PhysicalOf 12) and pages $(Get-PhysicalOf 5)-$(Get-PhysicalOf 12)"),
    @('page 13 and page 54', "page $(Get-PhysicalOf 13) and page $(Get-PhysicalOf 54)"),
    @('page 56 and index 55', "page $(Get-PhysicalOf 56) and index 55"),
    @('slides.json and homepage 40', 'slides.json and homepage 40')
)
foreach ($Case in $NavigationCases) {
    $Actual = Update-BaselineNavigationNumbers $Case[0] $Definition
    if ($Actual -cne $Case[1]) { throw "Navigation mapping mismatch: '$($Case[0])' gave '$Actual', expected '$($Case[1])'" }
}
if ((Update-RouteNote 'page 40; index 27; pages 23-24' 55 $Definition) -cne 'page 40; index 27; pages 23-24') { throw 'Current part 55 note was shifted again' }
if ((Update-RouteNote 'page 40; index 27; pages 23-24' 40 $Definition) -cne "page $(Get-PhysicalOf 40); index $Qx; pages $(Get-PhysicalOf 23)-$(Get-PhysicalOf 24)") { throw 'Update-RouteNote did not apply the mapping once' }
$UniqueTimings = @{}
foreach ($Slide in $Definition.slides | Where-Object { $_.part_number -le 26 -or $_.part_number -eq 55 }) {
    $Timing = [regex]::Match($Slide.notes, '(?m)^TIMING: (\d+) s')
    if (-not $Timing.Success) { throw 'Main-route source timing is missing' }
    $Seconds = [int]$Timing.Groups[1].Value
    if ($UniqueTimings.ContainsKey($Slide.code) -and $UniqueTimings[$Slide.code] -ne $Seconds) { throw 'Build variants have different slots' }
    $UniqueTimings[$Slide.code] = $Seconds
}
if (($UniqueTimings.Values | Measure-Object -Sum).Sum -ne 1470) { throw 'Expected 24:30 narration including added 45 seconds' }
$QxIndex = [array]::IndexOf(@($Definition.slides.code), 'QX')
if ($QxIndex -lt 0 -or $Definition.slides[$QxIndex + 1].code -cne 'B01' -or $Definition.slides[$QxIndex + 27].code -cne 'B27' -or
    $Definition.slides[$QxIndex + 28].code -cne 'B28') { throw 'Question-index or answer order changed' }
if ($Definition.schema_version -eq 3) {
    foreach ($Mutation in @('missing-slide', 'duplicate-slide', 'missing-demo', 'overrun', 'no-reserve', 'fractional-slot', 'missing-say', 'appendix-template')) {
        $Mutant = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
        switch ($Mutation) {
            'missing-slide' { $Mutant.presentation_route.steps[2].code = 'MISSING' }
            'duplicate-slide' { $Mutant.presentation_route.steps[2].code = 'S22' }
            'missing-demo' { $Mutant.presentation_route.demo_seconds = 0 }
            'overrun' { $Mutant.presentation_route.steps[2].seconds += 1 }
            'no-reserve' { $Mutant.presentation_route.reserve_seconds = 0 }
            'fractional-slot' { $Mutant.presentation_route.steps[2].seconds = 35.5 }
            'missing-say' { $Mutant.presentation_route.steps[2].say = '' }
            'appendix-template' { @($Mutant.slides | Where-Object code -CEQ 'B28')[0].baseline_number = 53 }
        }
        $Refused = $false
        try { Assert-DeckDefinition $Mutant } catch { $Refused = $true }
        if (-not $Refused) { throw "Pitch mutation was not refused: $Mutation" }
    }
    Write-Output 'Pitch route checks pass: eight denied mutations, B28 is rebuildable, demo and question reserve fit inside the 40-minute slot.'
}
Write-Output 'Insertion source checks pass: original notes, seven denied mutations, baseline mapping, literal navigation-number table, 24:30 shared-build timing, question index and answers B01-B27.'
if (-not $CandidatePath) { return }
$Baseline = [IO.Compression.ZipFile]::OpenRead((Join-Path $RepoRoot 'docs/capstone/source/baseline.pptx'))
$Candidate = [IO.Compression.ZipFile]::OpenRead($CandidatePath)
try {
    $Before = Get-PartDocument $Baseline 'ppt/presentation.xml'
    $After = Get-PartDocument $Candidate 'ppt/presentation.xml'
    $NS = Get-Namespaces $After
    $NS.AddNamespace('p14', 'http://schemas.microsoft.com/office/powerpoint/2010/main')
    $Ids = @($After.SelectNodes('/p:presentation/p:sldIdLst/p:sldId', $NS))
    $OfficeRelationships = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    $SectionExpected = @{}
    $CurrentSection = $null
    foreach ($Slide in $Definition.slides) {
        $Start = @($Definition.sections | Where-Object { [int]$_.first_part -eq (Get-DeckPartNumber $Slide) })
        if ($Start.Count) { $CurrentSection = $Start[0].name }
        $SectionExpected[[int](Get-DeckPartNumber $Slide)] = $CurrentSection
    }
    $Added = @()
    foreach ($Position in 0..($Ids.Count - 1)) {
        $RelationshipId = $Ids[$Position].GetAttribute('id', $OfficeRelationships)
        if ($RelationshipId -notmatch '^rId(?:Deployment|Appended)(\d+)$') { continue }
        $AddedPart = [int]$Matches[1]
        $AddedSpec = @($Definition.slides | Where-Object { (Get-DeckPartNumber $_) -eq $AddedPart })[0]
        if ($Position + 1 -ne $AddedSpec.number) { throw "Added part $AddedPart is not at physical position $($AddedSpec.number)" }
        $AddedSection = $After.SelectSingleNode("//p14:section/p14:sldIdLst/p14:sldId[@id='$($Ids[$Position].GetAttribute('id'))']", $NS)
        if (-not $AddedSection -or $AddedSection.ParentNode.ParentNode.name -cne $SectionExpected[$AddedPart]) { throw "Added part $AddedPart is in the wrong section" }
        $Added += $Ids[$Position]
    }
    if ($Added.Count -ne $Definition.slide_count - 54) { throw 'Unexpected number of added pages' }
    foreach ($AddedNode in $Added) { [void]$AddedNode.ParentNode.RemoveChild($AddedNode) }
    # Sections and order follow the manifest; every original slide ID must still be present once.
    foreach ($Document in @($Before, $After)) {
        $Sections = $Document.SelectSingleNode('//p14:sectionLst', $NS)
        foreach ($SectionNode in @($Sections.SelectNodes('p14:section', $NS))) { [void]$Sections.RemoveChild($SectionNode) }
        $Slides = $Document.SelectSingleNode('/p:presentation/p:sldIdLst', $NS)
        $Sorted = @($Slides.SelectNodes('p:sldId', $NS) | Sort-Object { [long]$_.GetAttribute('id') })
        foreach ($Node in $Sorted) { [void]$Slides.AppendChild($Node) }
    }
    if ($Definition.schema_version -eq 3) {
        $Custom = $After.SelectSingleNode('/p:presentation/p:custShowLst', $NS)
        if (-not $Custom) { throw 'Optional appendix custom show missing' }
        [void]$Custom.ParentNode.RemoveChild($Custom)
    }
    if ((Get-ByteHash (Get-XmlBytes $Before)) -cne (Get-ByteHash (Get-XmlBytes $After))) { throw 'Existing presentation IDs/sections/metadata changed' }
    $ActionCount = 0
    foreach ($Number in 1..54) {
        $Source = Get-PartDocument $Baseline "ppt/slides/slide$Number.xml"
        $Actual = Get-PartDocument $Candidate "ppt/slides/slide$Number.xml"
        $SourceActions = @($Source.SelectNodes('//a:hlinkClick | //a:hlinkMouseOver', (Get-Namespaces $Source)) | ForEach-Object OuterXml)
        $ActualActions = @($Actual.SelectNodes('//a:hlinkClick | //a:hlinkMouseOver', (Get-Namespaces $Actual)) | ForEach-Object OuterXml | Where-Object { $_ -notmatch 'rIdJump' })
        if (($SourceActions -join "`n") -cne ($ActualActions -join "`n")) { throw "Original action changed on part$Number" }
        $ActionCount += $ActualActions.Count
        $SourceRels = Get-PartDocument $Baseline "ppt/slides/_rels/slide$Number.xml.rels"
        $ActualRels = Get-PartDocument $Candidate "ppt/slides/_rels/slide$Number.xml.rels"
        $SourceTargets = @($SourceRels.DocumentElement.ChildNodes | Where-Object { $_.Type.EndsWith('/slide') } | ForEach-Object OuterXml)
        $ActualTargets = @($ActualRels.DocumentElement.ChildNodes | Where-Object { $_.Type.EndsWith('/slide') -and $_.Id -notlike 'rIdJump*' } | ForEach-Object OuterXml)
        if (($SourceTargets -join "`n") -cne ($ActualTargets -join "`n")) { throw "Fixed destination changed on part$Number" }
    }
    if ($ActionCount -ne 108) { throw 'Expected all 108 original fixed actions' }
    $Index = Get-PartDocument $Candidate 'ppt/slides/slide27.xml'
    $IndexText = @($Index.SelectNodes('//a:t', (Get-Namespaces $Index)) | ForEach-Object InnerText)
    foreach ($Answer in $Definition.slides | Where-Object { $_.code -match '^B\d\d$' -and $_.code -cne 'B28' }) {
        $Prefix = '^' + $Answer.code + ' · ' + $Answer.number + '\s'
        if ($Definition.audience_copy_revision) { $Prefix = '^' + $Answer.number + '\s' }
        if (@($IndexText | Where-Object { $_ -match $Prefix }).Count -ne 1) {
            throw "Visible index number differs from the physical destination: $($Answer.code)"
        }
    }
    if ($Definition.schema_version -eq 3) {
        $Appended = Get-PartDocument $Candidate 'ppt/slides/slide56.xml'
        $Labels = @($Appended.SelectNodes('//a:t', (Get-Namespaces $Appended)) | ForEach-Object InnerText)
        $QxNumber = @($Definition.slides | Where-Object code -CEQ 'QX')[0].number
        $InferenceNumber = @($Definition.slides | Where-Object code -CEQ 'S18')[0].number
        if ($Definition.audience_copy_revision -and ("Index: page $QxNumber" -cnotin $Labels -or "Topic: page $InferenceNumber" -cnotin $Labels)) {
            throw 'Appended-page labels must match their retained physical destinations'
        }
    }
    if ($Definition.notes_clock_revision) {
        $IndexPage = Get-PartDocument $Candidate 'ppt/slides/slide27.xml'
        $IndexRels = Get-PartDocument $Candidate 'ppt/slides/_rels/slide27.xml.rels'
        $Jumps = @($IndexRels.DocumentElement.ChildNodes | Where-Object { $_.Id -like 'rIdJump*' } | ForEach-Object Target | Sort-Object)
        $IndexLinks = @(@($Definition.slides | Where-Object code -CEQ 'QX')[0].index_links)
        $ExpectedJumps = (@($IndexLinks | ForEach-Object { "slide$($_.part).xml" } | Sort-Object) -join ',')
        if (($Jumps -join ',') -cne $ExpectedJumps -or @($IndexPage.SelectNodes('//a:hlinkClick[@*[local-name()=''id'' and contains(., ''rIdJump'')]]', (Get-Namespaces $IndexPage))).Count -ne $IndexLinks.Count) {
            throw 'Index rows must link to the pages their manifest index_links name'
        }
        $Chipless = @($Definition.slides | Where-Object { $_.code -cin @('S24', 'S25', 'S26', 'S27', 'S28', 'S29') } | ForEach-Object { [int]$_.part_number })
        $Holding = $Definition.slides | Where-Object code -CEQ 'QA'
        foreach ($Number in 57..$Definition.slide_count) {
            $Page = Get-PartDocument $Candidate "ppt/slides/slide$Number.xml"
            $Namespace = Get-Namespaces $Page
            $Links = @($Page.SelectNodes('//a:hlinkClick | //a:hlinkMouseOver', $Namespace))
            $Visible = (@($Page.SelectNodes('//a:t', $Namespace) | ForEach-Object InnerText) -join "`n")
            if ($Number -in $Chipless -and $Links.Count) { throw "Spoken page $Number must not carry navigation chips" }
            if ($Number -eq $Holding.part_number -and $Links.Count -ne 1) { throw 'The Q&A holding slide must carry only the question-index link' }
            if ($Number -notin $Chipless -and $Number -ne $Holding.part_number -and $Links.Count -ne 2) { throw "Appendix page $Number must keep only the return and index chips" }
            if ($Visible -match 'Topic: |Return to caller|Index: page' -and $Number -in $Chipless) { throw "Spoken page $Number shows a navigation label" }
            if ($Visible -match '\b(?:E\d{2}|S\d{2}[A-Z]?|B\d{2}|FR-?\d{3}|OQ-\d+)\b|#\d+|Detail: \.|PRs? ,|AMA Plan ,') { throw "Internal code or stripped fragment on page $Number" }
        }
        foreach ($Mutation in @('part', 'template', 'images', 'foreign-image')) {
            $Mutant = $Definition | ConvertTo-Json -Depth 60 | ConvertFrom-Json
            switch ($Mutation) {
                'part' { @($Mutant.slides | Where-Object code -CEQ 'S24')[0].part_number = 58 }
                'template' { @($Mutant.slides | Where-Object code -CEQ 'S24')[0].baseline_number = 4 }
                'images' { @($Mutant.slides | Where-Object code -CEQ 'S25')[0] | Add-Member images @(@{ asset = 'icon-home' }) }
                'foreign-image' { @($Mutant.slides | Where-Object code -CEQ 'S24')[0].images = @(@{ asset = 'cxo-architecture' }) }
            }
            $Refused = $false
            try { Assert-DeckDefinition $Mutant } catch { $Refused = $true }
            if (-not $Refused) { throw "Appended-page mutation was not refused: $Mutation" }
        }
        Write-Output 'Added pages pass: spoken pages carry no chips, appendix pages keep only return and index, no internal codes or stripped fragments, four malformed appended-page definitions refused.'
    }
    $Deployment = Get-PartDocument $Candidate 'ppt/slides/slide55.xml'
    $DeploymentNS = Get-Namespaces $Deployment
    $Equivalent = (Get-SlideInventory $Candidate 55).notes + "`n" +
        (@($Deployment.SelectNodes('//p:cNvPr[@descr]', $DeploymentNS) | ForEach-Object { $_.GetAttribute('descr') }) -join "`n")
    foreach ($Required in @('home sensors', 'IoT Hub', 'Event Hubs', 'validated', 'idempotent',
        'SQL', 'accepted observations', 'history', 'derived on read', 'Workbench',
        'five current helpers', 'Quality Verification', 'resident site', 'identity',
        'own-case', 'assisted', 'Blob', 'Foundry', 'private endpoints', 'DNS',
        'registry', 'Vault', 'Monitor', 'edge', 'token', 'background', 'queue', 'model', 'simulator', 'gated')) {
        if ($Equivalent -notmatch [regex]::Escape($Required)) { throw "Required deployment meaning is absent from actual notes/alternative text: $Required" }
    }
    if ($Deployment.SelectNodes("//p:pic[p:nvPicPr/p:cNvPr[contains(@name, 'architecture-azure-deployment')]]", $DeploymentNS).Count -ne 1) {
        throw 'Expected exactly one declared full deployment projection'
    }
    Write-Output 'Insertion package checks pass: deployment page in the product section, new pages and sections at their manifest positions, every existing slide ID and all108 original actions/destinations retained.'
    Write-Output 'Actual deployment notes/alternative-text extraction contains the full sensor chain, SQL derived-average responsibility, resident/quality boundaries, supporting services and all gated options.'
} finally {
    $Candidate.Dispose()
    $Baseline.Dispose()
}
