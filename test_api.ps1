$base = "http://127.0.0.1:8000/api/v1/tasks"

# CREATE
$body = @{ title="Smoke Test"; description="ps test"; status="pending"; priority=1 } | ConvertTo-Json
$post = Invoke-RestMethod -Uri $base -Method POST -ContentType "application/json" -Body $body
Write-Host "Created ID:" $post.id

# LIST (pretty)
Write-Host "`n---- LIST ----"
$tasks = Invoke-RestMethod -Uri $base -Method GET
$tasks | ForEach-Object { $_ | Format-List id,title,status,priority,created_at }

# GET missing (show error)
Write-Host "`n---- GET 999999 (expect 404) ----"
try {
  Invoke-RestMethod -Uri "$base/999999" -Method GET
} catch {
  $resp = $_.Exception.Response
  if ($resp) {
    $status = $resp.StatusCode.Value__
    $sr = New-Object System.IO.StreamReader($resp.GetResponseStream())
    $bodyText = $sr.ReadToEnd(); $sr.Close()
    Write-Host "Status: $status"
    try { $bodyText | ConvertFrom-Json | Format-List } catch { Write-Host "Raw: $bodyText" }
  } else { Write-Host "Error: $($_.Exception.Message)" }
}

# UPDATE first item (if exists)
if ($tasks -and $tasks.Count -gt 0) {
  $id = $tasks[0].id
  Write-Host "`n---- UPDATE $id ----"
  $update = @{ title="Updated Title"; description="Updated description"; status="completed"; priority=3 } | ConvertTo-Json
  Invoke-RestMethod -Uri "$base/$id" -Method PUT -ContentType "application/json" -Body $update | ConvertTo-Json -Depth 5
  # DELETE
  Write-Host "`n---- DELETE $id ----"
  Invoke-RestMethod -Uri "$base/$id" -Method DELETE | ConvertTo-Json -Depth 5
} else {
  Write-Host "No tasks to update/delete."
}
