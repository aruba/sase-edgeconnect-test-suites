
Steps to install http server in destination TG

sudo dnf install httpd
sudo systemctl enable httpd.service
sudo systemctl start httpd.service
create an index.html file in the /var/www/html/ and below content
<html>
    <head>
        <title>Hello world</title>
    </head>
    <body>
        Hello world!
    </body>
</html>

curl http://localhost to test the content

To change the default port 80 edit file /etc/httpd/conf/httpd.conf 

sed -i 's/Listen 80/Listen 45005/g' /etc/httpd/conf/httpd.conf 
sudo apachectl reload
sudo systemctl restart httpd.service

curl http://<redacted-ip>:45005

sed -i 's/Listen 45005/Listen 80/g' /etc/httpd/conf/httpd.conf 
sudo apachectl reload
sudo systemctl restart httpd.service

curl http://<redacted-ip>
