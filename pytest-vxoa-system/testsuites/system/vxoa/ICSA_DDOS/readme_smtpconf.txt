
smtp setup
https://gist.github.com/raelgc/6031274


#to send mail install mail utils in destination tg and local to verify sending e-mail is working properly or not

#yum install mailx -y
#mail -V
#echo "This is test email" | mail -s "Test Email" root@localhost
#tail -f /var/spool/mail/root


enter command with different port number from TGa to verify smtp traffic
curl smtp://<redacted-ip>:2525 -v
curl smtp://<redacted-ip>:25 -v
curl smtps://<redacted-ip>:465 -v  -- smtps
curl smtp://<redacted-ip>:587 -v

non default port
curl smtps://<redacted-ip>:252 -v