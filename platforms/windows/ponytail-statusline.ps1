$session = ($input | Out-String) | ConvertFrom-Json
$label = $session.model.display_name
$percent = $session.context_window.used_percentage
if ($null -ne $percent) { "$label | context $percent%" } else { "$label" }
