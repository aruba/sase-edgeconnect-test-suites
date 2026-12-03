to verify RSSP test cases we need to telnet in non-default port other than 23, below are the steps to change the telnet port in server configuration
Follow below steps in telnet server i.e destination TG

yum install telnet telnet-server -y
cp /etc/xinetd.d/telnet /etc/xinetd.d/stelnet

#### telnet file content

service stelnet
{
        disable = no
        flags = REUSE
        socket_type = stream
        wait = no
        user = root
        server = /usr/sbin/in.telnetd
        log_on_failure += USERID
        port = 9895
}

go to /etc/services file and add the below line

stelnet           9895/tcp                  #secure telnet port

service xinetd restart
service xinetd status
iptables -F
setenforce 0

now you can telnet from client TG on different port

to check open ports in server
yum install nmap
nmap <redacted-ip>

enter command from client
telnet <server ip > <port number>

change port number from 9895 to 23 once traffic verification is completed