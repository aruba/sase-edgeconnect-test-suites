DNS Proxy Performance Testcases Automation

Server :-- autofeat1-tga2
Client :-- autofeat1-tgc2

Configuration on autofeat1-TGC2
------------------------------------------------------------------------------------------------------------------------
DNS_query_data.txt file should be there for using dnsperf
[root@autofeat1-tgc2 ~]# ls
anaconda-ks.cfg     Documents             Music     setupLinux.sh                            Videos
Desktop             Downloads             Pictures  Templates
DNS_query_data.txt  initial-setup-ks.cfg  Public    tigervnc-server-1.9.0-3.fc28.x86_64.rpm
[root@autofeat1-tgc2 ~]#


Configuration on autofeat1-TGA2
------------------------------------------------------------------------------------------------------------------------
There should be file named "net.forward.zone" should be present at path given below
[root@autofeat1-tga2 ~]# cd /var/named
[root@autofeat1-tga2 named]# ls
autofeat1.zone  data  dynamic  named.ca  named.empty  named.localhost  named.loopback  net.forward.zone  slaves  srv.local.db
[root@autofeat1-tga2 named]#

This file should be defined in below zone file also :---

[root@autofeat1-tga2 ~]# cat /etc/named.rfc1912.zones
// named.rfc1912.zones:
//
// Provided by Red Hat caching-nameserver package
//
// ISC BIND named zone configuration for zones recommended by
// RFC 1912 section 4.1 : localhost TLDs and address zones
// and http://www.ietf.org/internet-drafts/draft-ietf-dnsop-default-local-zones-02.txt
// (c)2007 R W Franks
//
// See /usr/share/doc/bind*/sample/ for example named configuration files.
//

zone "localhost.localdomain" IN {
        type master;
        file "named.localhost";
        allow-update { none; };
};

zone "localhost" IN {
        type master;
        file "named.localhost";
        allow-update { none; };
};

zone "1.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.ip6.arpa" IN {
        type master;
        file "named.loopback";
        allow-update { none; };
};

zone "1.0.0.127.in-addr.arpa" IN {
        type master;
        file "named.loopback";
        allow-update { none; };
};

zone "0.in-addr.arpa" IN {
        type master;
        file "named.empty";
        allow-update { none; };
};

zone "com" IN {
         type master;
         file "autofeat1.zone";
         allow-update { none; };
};

zone "hazza.net" IN { type master;
  file "net.forward.zone";
  allow-update { none; };
};
[root@autofeat1-tga2 ~]#




