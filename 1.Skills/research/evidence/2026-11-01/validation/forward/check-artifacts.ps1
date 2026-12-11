$ErrorActionPreference = 'Stop'
$validationRoot = $PSScriptRoot
$fixtureRoot = Join-Path $validationRoot '../../fixtures'
$rows = Import-Csv (Join-Path $fixtureRoot 'runs.csv')
$aggregates = $rows | Group-Object domain,method | ForEach-Object {
    $group = $_.Group
    $totalAccepted = ($group | Measure-Object accepted -Sum).Sum
    $totalErrors = ($group | Measure-Object errors -Sum).Sum
    $totalN = ($group | Measure-Object n_total -Sum).Sum
    [PSCustomObject]@{
        domain=$group[0].domain
        method=$group[0].method
        seeds=$group.Count
        accepted_per_run=($group | Select-Object -ExpandProperty accepted -Unique) -join ','
        n_per_run=($group | Select-Object -ExpandProperty n_total -Unique) -join ','
        sum_errors=$totalErrors
        sum_accepted_repeated_tests=$totalAccepted
        selective_error_percent=[math]::Round(100*$totalErrors/$totalAccepted,8)
        observed_coverage_percent=[math]::Round(100*$totalAccepted/$totalN,8)
    }
}
$abstract = Get-Content -Raw (Join-Path $validationRoot 'A-abstract.md')
$wordCount = [regex]::Matches($abstract.Trim(), '\S+').Count
if ($wordCount -lt 180 -or $wordCount -gt 230) { throw "Abstract word count out of range: $wordCount" }
if ($rows.Count -ne 30) { throw "Unexpected run count: $($rows.Count)" }
$bib = Get-Content -Raw (Join-Path $validationRoot 'corrected-guo.bib')
if ($bib -notmatch '@inproceedings\{guo2018calibration,' -or $bib -notmatch 'year=\{2017\}') { throw 'Corrected citation key or year is wrong' }
$report = [PSCustomObject]@{
    abstract_word_count_whitespace=$wordCount
    word_count_convention='Whitespace-delimited words; hyphenated compounds count as one'
    row_count=$rows.Count
    bib_minimum_edit_check='Original key retained; year=2017'
    test_example_independence='Same fixed 1000 examples reused across five training seeds per domain; sums are repeated evaluations, not 5000 unique examples'
    aggregates=@($aggregates)
}
$report | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $validationRoot 'computed-checks.json')
$report | ConvertTo-Json -Depth 5
