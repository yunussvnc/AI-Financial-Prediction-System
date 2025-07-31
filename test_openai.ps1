$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    symbol = "AKBNK"
    prompt = "AKBNK hissesi hakkinda kisa analiz yap"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8001/ai/analyze" -Method Post -Headers $headers -Body $body
    Write-Host "✅ AI Analizi Başarılı!"
    Write-Host "Symbol: $($response.symbol)"
    Write-Host "Model: $($response.model_used)"
    Write-Host "Analiz:"
    Write-Host $response.analysis
}
catch {
    Write-Host "❌ Hata: $($_.Exception.Message)"
    Write-Host "Detay: $($_.ErrorDetails.Message)"
}
