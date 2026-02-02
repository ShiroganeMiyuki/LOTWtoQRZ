# LOTWtoQRZ
Sync your lotw log to QRZ.COM
input your information in the qrzconfig.json
the qrz TOTPsecret needs you go to qrz.com-account(https://www.qrz.com/manager/two-factor),and enable it ,you will get a QRcode,use your phone scan it ,you will have a secret name otpoath=xxx?secret=************,the "*******" part is the secret you need
once you filled the qrzconfig.json ,you can run run_qrz_sync.bat and you will get a information window that inform you the result of sync,if sync succeed the window will close automatically in 5 seconds and sync log will appear in the file directory
