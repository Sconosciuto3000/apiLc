$comfy = Start-Process -FilePath "$env:LOCALAPPDATA\Programs\@comfyorgcomfyui-electron\ComfyUI.exe"
$uvicorn = Start-Process -FilePath "uvicorn" -ArgumentList "scrip:app --host 127.0.0.1 --port 1234 --reload" -NoNewWindow -PassThru
Start-Sleep -Seconds 3
$cloudflared = Start-Process -FilePath "cloudflared" -ArgumentList "tunnel run --url 127.0.0.1:1234 --url 127.0.0.1:1234 apilc-backend" -NoNewWindow -PassThru
Write-Host "Avvio completato"

finally {
	Stop-Service -Id $comfy.Id -Force -ErrorAction -SilentlyContinue
	Stop-Service -Id $uvicorn.Id -Force -ErrorAction -SilentlyContinue
	Stop-Service -Id $cloudflared.Id -Force -ErrorAction -SilentlyContinue
	Write-Host "Arresto dei servizi terminato"
	Start-Sleep -Seconds 3
}