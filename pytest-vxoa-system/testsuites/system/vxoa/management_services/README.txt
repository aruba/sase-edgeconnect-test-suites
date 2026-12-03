Some points to note
===================
=> Radius and TACACS+ needs to be installed on tga.
=> Use command "systemctl status radiusd" to check radius service status.
=> Use command "systemctl status tac_plus" to check tacacs+ service status.
=> Use command "systemctl restart radiusd" to restart radius service
=> Use command "systemctl restart tac_plus" to restart tacacs+ service.
=> Backup of /etc/tac_plus.conf is present here at config_files directory in scripts directory.
=> Backup of /etc/raddb/clients.conf and /etc/raddb/users files are present here at config_files directory in scripts directory.

How to Install TACACS
=====================
cd /etc/yum.repos.d/
[root@server yum.repos.d]# vim nux-misc.repo
We will create a new repository file where we can grab tac_plus. This is what you should enter:

[nux-misc]
name=Nux Misc
baseurl=http://li.nux.ro/download/nux/misc/el6/x86_64/
enabled=0
gpgcheck=1
gpgkey=http://li.nux.ro/download/nux/RPM-GPG-KEY-nux.ro
Save the file and install tac_plus with the following command:

[root@server ~]#yum --enablerepo=nux-misc install tac_plus
That’s all you need to do. All configuration is done from a single config file. Let’s take a look at its contents:

[root@server /]# cp /etc/tac_plus.conf /etc/tac_plus.conf.original
[root@server /]# vi /etc/tac_plus.conf
Edit the file

systemctl start tac_plus

How to Install RADIUS
=====================
yum -y install freeradius
systemctl start radiusd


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