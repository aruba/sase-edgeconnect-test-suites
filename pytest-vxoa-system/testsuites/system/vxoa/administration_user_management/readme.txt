Some points to note
===================
=> Radius and TACACS+ needs to be installed on TGs (tga and tgb) and Wanems (wanem1 and wanem2).
=> TGs and Wanems are running Fedora release 32 (Thirty Two) / FC32
=> Use command "service radiusd status" or "/bin/systemctl status radiusd.service" to check radius service status.
=> Use command "service tac_plus status" or "/bin/systemctl status tac_plus.service" to check tacacs+ service status.
=> Use command "service radiusd restart" or "/bin/systemctl status radiusd.service" to restart radius service
=> Use command "service tac_plus restart" or "/bin/systemctl status tac_plus.service" to restart tacacs+ service.
=> Backup of /etc/tac_plus.conf is present here at scripts directory.
=> Backup of /etc/raddb/clients.conf and /etc/raddb/users files are present here at scripts directory.
=> Radius on wanem2 should be on port 11812

How to check the status of radius service
=========================================
[root@systest7-tga etc]# service radiusd status
Redirecting to /bin/systemctl status radiusd.service
● radiusd.service - FreeRADIUS high performance RADIUS server.
     Loaded: loaded (/usr/lib/systemd/system/radiusd.service; disabled; vendor preset: disabled)
     Active: active (running) since Wed 2023-02-22 13:41:54 PST; 1 day 11h ago
    Process: 64760 ExecStartPre=/bin/chown -R radiusd.radiusd /var/run/radiusd (code=exited, status=0/SUCCESS)
    Process: 64762 ExecStartPre=/bin/sh /etc/raddb/certs/bootstrap (code=exited, status=0/SUCCESS)
    Process: 64769 ExecStartPre=/usr/sbin/radiusd -C (code=exited, status=0/SUCCESS)
    Process: 64771 ExecStart=/usr/sbin/radiusd -d /etc/raddb (code=exited, status=0/SUCCESS)
   Main PID: 64773 (radiusd)
      Tasks: 6 (limit: 4664)
     Memory: 76.4M
        CPU: 121ms
     CGroup: /system.slice/radiusd.service
             └─64773 /usr/sbin/radiusd -d /etc/raddb

Feb 22 13:41:54 systest7-tga systemd[1]: Starting FreeRADIUS high performance RADIUS server....
Feb 22 13:41:54 systest7-tga sh[64766]: server.pem: OK
Feb 22 13:41:54 systest7-tga systemd[1]: Started FreeRADIUS high performance RADIUS server..
[root@systest7-tga etc]#


Checking radius ports:-
[root@systest7-tga etc]# netstat -an | grep "1812\|1813"
udp        0      0 <redacted-ip>:18120         0.0.0.0:*
udp        0      0 0.0.0.0:1812            0.0.0.0:*      <<== for authentication
udp        0      0 0.0.0.0:1813            0.0.0.0:*      <<== for accounting
udp6       0      0 :::1812                 :::*           <<== For ipv6
udp6       0      0 :::1813                 :::*           <<== For ipv6
[root@systest7-tga etc]#

Use command "service radius restart" to restart radius service.

How to check the status of tacacs+ service
==========================================
[root@systest7-tga etc]# service tac_plus status
/etc/init.d/tac_plus: line 22: [: =: unary operator expected
● tac_plus.service - LSB: TACACS+ server based on Cisco source release
     Loaded: loaded (/etc/rc.d/init.d/tac_plus; generated)
     Active: active (running) since Wed 2023-02-22 13:41:55 PST; 1 day 12h ago
       Docs: man:systemd-sysv-generator(8)
    Process: 64805 ExecStart=/etc/rc.d/init.d/tac_plus start (code=exited, status=0/SUCCESS)
      Tasks: 1 (limit: 4664)
     Memory: 760.0K
        CPU: 258ms
     CGroup: /system.slice/tac_plus.service
             └─64815 /usr/bin/tac_plus -C /etc/tac_plus.conf

Checking tacacs+ ports:-
[root@systest7-tga etc]# netstat -an | grep 49
tcp        0      0 0.0.0.0:49797           0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:49              0.0.0.0:*               LISTEN   <<==

Use command "service tac_plus restart" to restart tacacs+ service.


How to Install TACACS Plus on Fedora Linux / RedHat
===================================================
[root@systest7-tga ~]# cd /etc/yum.repos.d/
[root@systest7-tga ~]# vi /etc/yum.repos.d/tacacs-plus.repo
Add following lines into the file:
[tacacs-plus]
name=TACACS Plus
baseurl=http://li.nux.ro/download/nux/misc/el6/x86_64/
enabled=1
gpgcheck=1
gpgkey=http://li.nux.ro/download/nux/RPM-GPG-KEY-nux.ro

[root@systest7-tga ~]# yum update
[root@systest7-tga ~]# yum install tac_plus
[root@systest7-tga ~]# cp /etc/tac_plus.conf /etc/tac_plus.conf.original
[root@systest7-tga ~]# vi /etc/tac_plus.conf
Edit the file
[root@systest7-tga ~]# service tac_plus status
[root@systest7-tga ~]# service tac_plus restart
[root@systest7-tga ~]# service tac_plus status
[root@systest7-tga ~]# netstat -an | grep 49
<other output omitted for brevity>
tcp        0      0 0.0.0.0:49797           0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:49              0.0.0.0:*               LISTEN      <=== tacacs+
<other output omitted for brevity>
[root@systest7-tga ~]# service tac_plus reload
[root@systest7-tga ~]# /bin/systemctl status tac_plus.service <= This cmd works too

Backup of /etc/tac_plus.conf is present in testbed backup box folder.

How to Install RADIUS on Fedora Linux / Redhat
==============================================
Brien from lab team helped to install radius on TGs and Wanems.
Following steps though not used for current installation can be used:-
sudo yum -y install freeradius freeradius-utils systemctl start radiusd.service
systemctl enable radiusd.service
systemctl status radiusd.service 
To Uninstall:
yum remove freeradius

Backup of /etc/raddb/clients.conf and /etc/raddb/users files are present in testbed backup box folder.

Radius on wanem2 should be on port 11812
----------------------------------------
vi /etc/raddb/sites-available/default
        #  Port on which to listen.
        #  Allowed values are:
        #       integer port number (1812)
        #       0 means "use /etc/services for the proper port"
        port = 0
       CHANGE ABOVE LINE TO:
        port = 11812

[root@systest7-wanem2 raddb]# service radiusd restart
[root@systest7-wanem2 raddb]# service radiusd status

[root@systest7-wanem2 etc]# netstat -an | grep 1812
udp        0      0 0.0.0.0:11812           0.0.0.0:*    <== Note the port is now 11812
udp        0      0 <redacted-ip>:18120         0.0.0.0:*
udp6       0      0 :::1812                 :::*

####################################################################################################
Issues Faced and Solutions:
####################################################################################################
radiusd service is in failed state with error server.pem: verification failed
-----------------------------------------------------------------------------
Solution:-
After going through following two links, came up with below workaround steps to restart the service.
https://bugzilla.redhat.com/show_bug.cgi?id=1912059
https://bugzilla.redhat.com/show_bug.cgi?id=1905888
Steps:
cd /etc/raddb/certs
make destroycerts
service radiusd restart
service radiusd status   <== It will be in active (running) state now

