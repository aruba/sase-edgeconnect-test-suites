
FTP server installation on destination TG

dnf install vsftpd
#####modify config file

 vi /etc/vsftpd/vsftpd.conf
 ##################uncomment below lines###########
anonymous_enable=NO
ascii_upload_enable=YES
ascii_download_enable=YES
ftpd_banner=Welcome to blah FTP service.


adduser newuser
passwd newuser  ---> enter your password as <redacted> for newuser

systemctl enable vsftpd.service
systemctl start vsftpd.service
systemctl status vsftpd.service


from client do FTP to server

[root@offshore9-tgb folder1]# ftp <redacted-ip>
Connected to <redacted-ip> (<redacted-ip>).
220 Welcome to blah FTP service.
Name (<redacted-ip>:root): newuser
331 Please specify the password.
Password:
230 Login successful.
Remote system type is UNIX.
Using binary mode to transfer files.
ftp>
ftp>
ftp> exit
221 Goodbye.
[root@offshore9-tgb folder1]#

To change ftp port number in /etc/vsftpd/vsftpd.conf
listen_port=201
ftp_data_port=202

sed -i 's/listen_port=21/listen_port=44211/g' /etc/vsftpd/vsftpd.conf
sed -i 's/ftp_data_port=20/ftp_data_port=44312/g' /etc/vsftpd/vsftpd.conf
sed -i 's/ftp             21/ftp             44211/g' /etc/services
sed -i 's/ftp-data        20/ftp-data        44312/g' /etc/services

systemctl enable vsftpd.service
systemctl start vsftpd.service
systemctl status vsftpd.service


Restore default
 
sed -i 's/listen_port=44211/listen_port=21/g' /etc/vsftpd/vsftpd.conf
sed -i 's/ftp_data_port=44312/ftp_data_port=20/g' /etc/vsftpd/vsftpd.conf
sed -i 's/ftp             44211/ftp             21/g' /etc/services
sed -i 's/ftp-data        44312/ftp-data        20/g' /etc/services
 
