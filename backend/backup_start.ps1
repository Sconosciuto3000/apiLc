rundll32.exe user32.dll,LockWorkStation

Start-Process -FilePath "C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\.venv\Scripts\python.exe" -ArgumentList '-s ComfyUI\main.py --feature-flag show_signin_button=true --feature-flag enable_telemetry=true --enable-assets --enable-agent --enable-manager --extra-model-paths-config "C:\Users\moran\AppData\Roaming\Comfy Desktop\instance-model-paths\inst-1795544879945.yaml" --input-directory C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\input --output-directory C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Shared\output --listen 127.0.0.1 --port 8188' -WorkingDirectory "C:\Users\moran\AppData\Local\Comfy-Desktop\ComfyUI-Installs\ComfyUI" -PassThru
Start-Sleep -Seconds 20
Write-Host "Avvio completato"
Start-Process -FilePath "uvicorn" -ArgumentList "scrip:app --host 127.0.0.1 --port 1234 --reload" -PassThru
Start-Sleep -Seconds 5
Start-Process -FilePath "cloudflared" -ArgumentList "tunnel run --url 127.0.0.1:1234 apilc-backend" -PassThru
