import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslServerTrafficgenPrepare
]
class SslServerTrafficgenPrepare(FlowsHelpers,TestCase):
    """
    VXOA-43704:
    Connect to server-side traffic generator,Synchronize the system time,
    Create PKI with CAs,create host certificates signed by CAs,generate test files and the
    digests to verify files integrity after downloads,check existing web server configuration,
    configure IP,interface aliases and SSL configuration for the virtual web hosts,check updated
    web server configuration and start the daemon.
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]['tgsess']  # Traffic Generator A
        self.tgb = self.tgs[1]['tgsess']  # Traffic Generator B
        self.tga_address = self.tgs[0]['mgmt_addr']
        self.tgb_address = self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem = createWanemCliSession()
        self.wanem1_ip = self.drive_data['auto5wanem1_eth1'][0]
        self.spa_ip = self.drive_data['auto5spa'][0]
        self.spb_ip = self.drive_data['auto5spb'][0]
        self.auto5tgb_eth1 = self.tb_para['TG2_DPIP']

    def create_pki(self):
        pki='/root/tools/bin/ssl_san_pki.sh'
        self.step.genStep("Configure root CA")
        self.tgb.execute("%s root"%(pki))
        self.step.genStep("Configure sub CA for the Branch appliance")
        self.tgb.execute("%s sub branch" % (pki))
        self.step.genStep("Configure sub CA for the HQ appliance")
        self.tgb.execute("%s sub hq" % (pki))
        self.tgb.execute("%s san_root" % (pki))

    def create_host_certs(self,arg1):
        self.step.genStep("Create host certificates and sign them with the specified CA certificate")
        pki='/root/tools/bin/ssl_san_pki.sh'
        ca=arg1
        self.step.genStep("Configure SSLv3 web servers signed by specified CA")
        self.tgb.execute("%s host web-ssl-rsa-rc4-md5 %s"%(pki,ca))
        self.tgb.execute("%s host web-ssl-rsa-rc4-sha1 %s"%(pki,ca))
        self.tgb.execute("%s host web-ssl-rsa-3des-sha1 %s"%(pki,ca))
        self.tgb.execute("%s host web-ssl-rsa-aes128-sha1 %s"%(pki,ca))
        self.tgb.execute("%s host web-ssl-rsa-aes256-sha1 %s"%(pki,ca))

        self.step.genStep("Configure TLSv1 web servers signed by CA")
        self.tgb.execute("%s host web-tls-rsa-rc4-md5 %s" % (pki, ca))
        self.tgb.execute("%s host web-tls-rsa-rc4-sha1 %s" % (pki, ca))
        self.tgb.execute("%s host web-tls-rsa-3des-sha1 %s" % (pki, ca))
        self.tgb.execute("%s host web-tls-rsa-aes128-sha1 %s" % (pki, ca))
        self.tgb.execute("%s host web-tls-rsa-aes256-sha1 %s" % (pki, ca))
        self.tgb.execute("%s san_host serversan root_san_ca" % (pki))

    def create_test_files(self):
        gen='/root/tools/bin/ssl_genfile.sh'
        self.tgb.execute("%s 100k 100"%(gen))

    def config_web_prolog(self):
        conf='/root/tools/bin/ssl_san_apache_conf.sh'
        web='/usr/sbin/httpd'
        self.step.genStep("Check if Apache is available")
        self.tgb.execute("/bin/ls %s"%(web))
        self.step.genStep("Stop Apache before checking its configuration")
        self.tgb.execute("%s -k stop"%(web))
        self.step.genStep("Restore previous Apache backup(if possible)")
        self.tgb.execute("%s restore"%(conf))
        self.step.genStep("Check Apache existing configuration")
        self.tgb.execute("%s -t"%(web))
        self.step.genStep("Check Apache existing configuration for the virtual web servers")
        self.tgb.execute("%s -S"%(web))
        self.step.genStep("Restart network to cleanup any non-persistent interface aliases")
        self.tgb.execute("/etc/init.d/network restart")
        self.step.genStep("Cleanup old backup and virtual web hosts configuration")
        self.tgb.execute("%s clean" %(conf))
        self.step.genStep("Backup Apache SSL configuration")
        self.tgb.execute("%s backup" %(conf))

    def config_web_host(self,arg1,arg2,arg3,arg4,arg5,arg6,arg7):
        eth='eth3'
        conf='/root/tools/bin/ssl_san_apache_conf.sh'
        hosts='/tmp/ssl_test/hosts.conf'
        self.step.genStep("Configure interface alias and IP address")
        outip=re.sub(r'\.(\d+)$', ".%s"%(arg1),self.auto5tgb_eth1)
        self.tgb.execute("ip addr add %s dev %s label %s:%s"%(outip,eth,eth,arg2))
        self.step.genStep("Add virtual web host to the Apache ssl configuration")
        self.tgb.execute("%s add %s %s %s %s %s %s"%(conf,arg3,outip,arg4,arg5,arg6,arg7))
        self.step.genStep("Add <hostname:ip> pair to the hosts configuration file for the client-side trafficgen")
        self.tgb.execute("echo \"%s %s\" >> %s "%(outip,arg3,hosts))


    def config_web_hosts(self):
        hosts="/tmp/ssl_test/hosts.conf"
        self.step.genStep("Remove previously generated hosts.conf file")
        self.tgb.execute("/bin/rm -f %s"%(hosts))
        self.step.genStep("SSLv3 RSA RC4 MD5")
        self.config_web_host('101','101','web-ssl-rsa-rc4-md5','SSLv3','RC4','MD5','nosan')

        self.step.genStep("SSLv3 RSA RC4 SHA1")
        self.config_web_host('102', '102', 'web-ssl-rsa-rc4-sha1', 'SSLv3', 'RC4', 'SHA1', 'nosan')

        self.step.genStep("SSLv3 RSA 3DES SHA1")
        self.config_web_host('103', '103', 'web-ssl-rsa-3des-sha1', 'SSLv3', '3DES', 'SHA1', 'nosan')

        self.step.genStep("SSLv3 RSA AES(128-bit) SHA1")
        self.config_web_host('104', '104', 'web-ssl-rsa-aes128-sha1', 'SSLv3', 'AES128', 'SHA1', 'nosan')

        self.step.genStep("SSLv3 RSA AES(256-bit) SHA1")
        self.config_web_host('105', '105', 'web-ssl-rsa-aes256-sha1', 'SSLv3', 'AES256', 'SHA1', 'nosan')

        self.step.genStep("TLSv1 RSA RC4 MD5")
        self.config_web_host('106', '106', 'web-tls-rsa-rc4-md5', 'TLSv1', 'RC4', 'MD5', 'nosan')

        self.step.genStep("TLSv1 RSA RC4 SHA1")
        self.config_web_host('107', '107', 'web-tls-rsa-rc4-sha1', 'TLSv1', 'RC4', 'SHA1', 'nosan')

        self.step.genStep("TLSv1 RSA 3DES SHA1")
        self.config_web_host('108', '108', 'web-tls-rsa-3des-sha1', 'TLSv1', '3DES', 'SHA1', 'nosan')

        self.step.genStep("TLSv1 RSA AES(128-bit) SHA1")
        self.config_web_host('109', '109', 'web-tls-rsa-aes128-sha1', 'TLSv1', 'AES128', 'SHA1', 'nosan')

        self.step.genStep("TLSv1 RSA AES(256-bit) SHA1")
        self.config_web_host('110', '110', 'web-tls-rsa-aes256-sha1', 'TLSv1', 'AES256', 'SHA1', 'nosan')

        self.step.genStep("Host SAN certificate")
        self.config_web_host('111', '111', 'serversan', 'TLSv1', 'AES128', 'SHA1', 'san')

        self.step.genStep("Copy hosts.conf file so that we can access it from a default Apache dir /var/www/html")
        self.tgb.execute("/bin/ls %s"%(hosts))

    def config_web_epilog(self):
        conf='/root/tools/bin/ssl_san_apache_conf.sh'
        web='/usr/sbin/httpd'
        self.step.genStep("Switch Apache to use the new configuration")
        self.tgb.execute("%s update"%(conf))
        self.step.genStep("Start Apache after checking its configuration")
        self.tgb.execute("%s -k start"%(web))
        self.step.genStep("Check if Apache is listening on port 443")
        self.tgb.execute("/bin/netstat -lnt")


    def test_SslServerTrafficgenPrepare(self):
        self.step.genStep("Synchronize the system time")
        spa_output1=self.spsessions[0].execute("show ntp")
        str=' '.join(spa_output1.split())
        ntpserver= re.findall(r'NTP server (.+) Enabled:',str)[0]
        self.tgb.execute("ntpdate %s"%(ntpserver))

        self.step.genStep("Create PKI with CAs")
        self.create_pki()
        self.step.genStep("Create host certificates signed by CAs")
        self.create_host_certs('root_ca')
        self.create_host_certs('branch')
        self.create_host_certs('hq')

        self.step.genStep("Generate test files and the digests to verify files integrity after downloads")
        self.create_test_files()

        self.step.genStep("Check existing web server configuration")
        self.config_web_prolog()

        self.step.genStep("Configure IP,interface aliases and SSL configuration for the virtual web hosts")
        self.config_web_hosts()

        self.step.genStep("Check updated web server configuration and start the daemon")
        self.config_web_epilog()
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
