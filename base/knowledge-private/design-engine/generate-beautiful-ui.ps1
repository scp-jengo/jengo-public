# Multi-Pass Beautiful UI Generator
# Orchestrates Claude to generate Lovable-quality UIs

param(
    [Parameter(Mandatory=$true)]
    [string]$Description,

    [Parameter(Mandatory=$false)]
    [ValidateSet('saas-landing', 'dashboard', 'marketing', 'ecommerce')]
    [string]$LayoutPattern = 'saas-landing',

    [Parameter(Mandatory=$false)]
    [ValidateSet('saas-modern', 'fintech', 'ecommerce')]
    [string]$ColorPalette = 'saas-modern',

    [Parameter(Mandatory=$false)]
    [string]$OutputDir = "E:\jengo\documents\output\generated-ui",

    [Parameter(Mandatory=$false)]
    [switch]$SkipCritique,

    [Parameter(Mandatory=$false)]
    [switch]$Verbose
)

$ErrorActionPreference = "Stop"

# Load design system
$designSystemPath = "C:\scripts\design-engine\design-system"
$layoutPatternsPath = "C:\scripts\design-engine\layout-patterns"
$componentPatternsPath = "C:\scripts\design-engine\component-patterns"
$critiqueRulesPath = "C:\scripts\design-engine\critique-rules"

# Create output directory
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

# Load design system files
$colors = Get-Content "$designSystemPath\colors.json" -Raw | ConvertFrom-Json
$typography = Get-Content "$designSystemPath\typography.json" -Raw | ConvertFrom-Json
$spacing = Get-Content "$designSystemPath\spacing.json" -Raw | ConvertFrom-Json
$elevation = Get-Content "$designSystemPath\elevation.json" -Raw | ConvertFrom-Json
$motion = Get-Content "$designSystemPath\motion.json" -Raw | ConvertFrom-Json

# Load layout pattern
$layoutPatternFile = "$layoutPatternsPath\$LayoutPattern.md"
if (Test-Path $layoutPatternFile) {
    $layoutPattern = Get-Content $layoutPatternFile -Raw
} else {
    Write-Error "Layout pattern not found: $LayoutPattern"
    exit 1
}

Write-Host "`n=== BEAUTIFUL UI GENERATOR ===" -ForegroundColor Cyan
Write-Host "Description: $Description" -ForegroundColor White
Write-Host "Layout: $LayoutPattern" -ForegroundColor White
Write-Host "Palette: $ColorPalette" -ForegroundColor White
Write-Host ""

# PASS 1: Generate Structure
Write-Host "[PASS 1/4] Generating structure..." -ForegroundColor Yellow

$structurePrompt = @"
You are generating the STRUCTURE ONLY for a website.

DESCRIPTION: $Description

LAYOUT PATTERN:
$layoutPattern

INSTRUCTIONS:
1. Generate React + TypeScript component structure
2. Use semantic HTML (header, nav, section, footer)
3. Include all sections from the layout pattern
4. DO NOT add any styling yet (no Tailwind classes)
5. Use placeholder content that makes sense
6. Export as default component

OUTPUT: Single React component file with structure only.
"@

Write-Host $structurePrompt -ForegroundColor Gray

# Save prompts for reference
$structurePrompt | Out-File "$OutputDir\pass1-structure-prompt.txt"

Write-Host "`n[Waiting for Pass 1 completion - structure should be in $OutputDir\structure.tsx]" -ForegroundColor Cyan
Write-Host "Generate the structure and save it as 'structure.tsx', then press Enter to continue..." -ForegroundColor Yellow
Read-Host

# PASS 2: Apply Design System
Write-Host "`n[PASS 2/4] Applying design system..." -ForegroundColor Yellow

$selectedPalette = $colors.palettes.$ColorPalette
$paletteJson = $selectedPalette | ConvertTo-Json -Depth 10

$designSystemPrompt = @"
You are applying a DESIGN SYSTEM to existing structure.

INPUT FILE: $OutputDir\structure.tsx

DESIGN SYSTEM:
- Colors: $paletteJson
- Typography scale: $($typography.scale | ConvertTo-Json)
- Spacing scale: $($spacing.scale | ConvertTo-Json)
- Border radius: $($elevation.borderRadius | ConvertTo-Json)
- Shadows: $($elevation.shadows | ConvertTo-Json)

TYPOGRAPHY RULES:
$($typography.hierarchyRules | ConvertTo-Json -Depth 10)

SPACING RULES:
$($spacing.rhythmRules | ConvertTo-Json -Depth 10)

INSTRUCTIONS:
1. Read the structure.tsx file
2. Apply Tailwind classes following the design system
3. Use ONLY values from the design system (no arbitrary values)
4. Follow typography hierarchy rules exactly
5. Follow spacing rhythm rules exactly
6. Use color palette semantic mappings
7. Add rounded corners and shadows per component type

CONSTRAINTS:
- Hero headline: text-6xl font-bold leading-tight
- Section headlines: text-4xl font-bold
- Body text: text-base leading-relaxed text-neutral-600
- Section padding: py-24 (desktop)
- Container: max-w-7xl mx-auto px-8

OUTPUT: Updated component with full Tailwind styling.
Save as 'styled.tsx'
"@

$designSystemPrompt | Out-File "$OutputDir\pass2-design-system-prompt.txt"

Write-Host "`n[Waiting for Pass 2 completion - styled component should be in $OutputDir\styled.tsx]" -ForegroundColor Cyan
Write-Host "Apply design system and save as 'styled.tsx', then press Enter to continue..." -ForegroundColor Yellow
Read-Host

# PASS 3: Critique and Improve
if (-not $SkipCritique) {
    Write-Host "`n[PASS 3/4] Critique and improve..." -ForegroundColor Yellow

    $visualHierarchy = Get-Content "$critiqueRulesPath\visual-hierarchy.md" -Raw

    $critiquePrompt = @"
You are CRITIQUING and IMPROVING a UI design.

INPUT FILE: $OutputDir\styled.tsx

CRITIQUE RULES:
$visualHierarchy

INSTRUCTIONS:
1. Read the styled.tsx file
2. Analyze visual hierarchy (size, weight, color, spacing)
3. Check spacing rhythm (all values from scale?)
4. Check responsive breakpoints
5. Identify any issues
6. Fix all issues
7. Improve overall polish

SPECIFIC CHECKS:
- [ ] Hero headline at least text-5xl
- [ ] Clear size progression (h1 > h2 > h3 > body)
- [ ] Color hierarchy (900 > 600 > 500)
- [ ] Section padding py-24
- [ ] Generous gaps (gap-12 for grids)
- [ ] Rounded corners on cards (rounded-2xl)
- [ ] Shadows on elevated elements
- [ ] Hover states on interactive elements

OUTPUT: Improved component with fixes applied.
Save as 'improved.tsx'
"@

    $critiquePrompt | Out-File "$OutputDir\pass3-critique-prompt.txt"

    Write-Host "`n[Waiting for Pass 3 completion - improved component should be in $OutputDir\improved.tsx]" -ForegroundColor Cyan
    Write-Host "Critique and improve, save as 'improved.tsx', then press Enter to continue..." -ForegroundColor Yellow
    Read-Host
}

# PASS 4: Add Polish
Write-Host "`n[PASS 4/4] Adding polish..." -ForegroundColor Yellow

$polishPrompt = @"
You are adding FINAL POLISH to a UI.

INPUT FILE: $OutputDir\$(if ($SkipCritique) { 'styled.tsx' } else { 'improved.tsx' })

MOTION SYSTEM:
$($motion | ConvertTo-Json -Depth 10)

INSTRUCTIONS:
1. Add hover states to all interactive elements
2. Add focus states for accessibility
3. Add subtle transitions (transition-all duration-200)
4. Consider adding motion effects:
   - Buttons: hover:shadow-lg hover:-translate-y-1
   - Cards: hover:shadow-xl hover:-translate-y-2
   - Links: hover:opacity-80
5. Ensure all images have proper aspect ratios
6. Add loading states if applicable
7. Add proper alt text for images
8. Final accessibility check (ARIA labels, semantic HTML)

POLISH CHECKLIST:
- [ ] All buttons have hover states
- [ ] All cards have hover effects
- [ ] Smooth transitions on all interactive elements
- [ ] Proper focus states (ring-2 ring-primary-500)
- [ ] Images have alt text
- [ ] Links are visually distinct
- [ ] Consistent animation timing

OUTPUT: Production-ready component.
Save as 'final.tsx'
"@

$polishPrompt | Out-File "$OutputDir\pass4-polish-prompt.txt"

Write-Host "`n[Waiting for Pass 4 completion - final component should be in $OutputDir\final.tsx]" -ForegroundColor Cyan
Write-Host "Add polish and save as 'final.tsx', then press Enter to complete..." -ForegroundColor Yellow
Read-Host

# Generate summary
Write-Host "`n=== GENERATION COMPLETE ===" -ForegroundColor Green
Write-Host ""
Write-Host "Output files:" -ForegroundColor White
Write-Host "  - structure.tsx    (Pass 1: Structure)" -ForegroundColor Gray
Write-Host "  - styled.tsx       (Pass 2: Design System)" -ForegroundColor Gray
if (-not $SkipCritique) {
    Write-Host "  - improved.tsx     (Pass 3: Critique)" -ForegroundColor Gray
}
Write-Host "  - final.tsx        (Pass 4: Polish)" -ForegroundColor Cyan
Write-Host ""
Write-Host "Location: $OutputDir" -ForegroundColor White
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Review final.tsx" -ForegroundColor White
Write-Host "2. Copy to your React project" -ForegroundColor White
Write-Host "3. Install dependencies: npm install lucide-react" -ForegroundColor White
Write-Host "4. Test responsiveness" -ForegroundColor White
Write-Host ""
