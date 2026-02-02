# LOTWtoQRZ
Sync your lotw log to QRZ.COM
input your information in the qrzconfig.json
the qrz TOTPsecret needs you go to qrz.com-account(https://www.qrz.com/manager/two-factor),and enable it ,you will get a QRcode,use your phone scan it ,you will have a secret name otpoath=xxx?secret=************,the "*******" part is the secret you need
once you filled the qrzconfig.json ,you can run run_qrz_sync.bat and you will get a information window that inform you the result of sync,if sync succeed the window will close automatically in 5 seconds and sync log will appear in the file directory

在qrzconfig.json中输入您的信息
获取QRZ TOTP密钥需访问qrz.com账户页面(https://www.qrz.com/manager/two-factor)并启用该功能，您将获得一个二维码，用手机扫描后即可获取密钥名称otpoath=xxx?secret=************，其中“*******”即为所需密钥
填写qrzconfig.json后运行run_qrz_sync.bat，系统将弹出同步结果提示窗口。若同步成功，窗口将在5秒后自动关闭，同步日志将保存在指定文件目录中
