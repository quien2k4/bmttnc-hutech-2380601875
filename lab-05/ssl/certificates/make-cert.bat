@echo off
cd /d "%~dp0"
"C:\Program Files\Git\usr\bin\openssl.exe" req -new -x509 -newkey rsa:2048 -nodes -keyout server-key.key -out server-cert.crt -days 365 -config server-cert.cnf
if errorlevel 1 exit /b 1
echo Certificate generated successfully.