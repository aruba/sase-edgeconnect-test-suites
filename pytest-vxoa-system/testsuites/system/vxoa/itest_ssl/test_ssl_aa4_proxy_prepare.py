import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslProxyPrepare
]
class SslProxyPrepare(FlowsHelpers,TestCase):
    """
    VXOA-43700:Configure on routes on Branch appliance so we can copy certs and keys.
    Configure Branch appliance,configure HQ appliance.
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
        self.tga_address=self.tgs[0]['mgmt_addr']
        self.tgb_address=self.tgs[1]['mgmt_addr']
        self.auto5spa_bvi0 = self.tb_para['SP1_APPIP']
        self.auto5spb_bvi0 = self.tb_para['SP2_APPIP']
        self.wanem=createWanemCliSession()
        self.wanem1_ip=self.drive_data['auto5wanem1_eth1'][0]
        self.auto5tgb_eth1 = self.tb_para['TG2_DPIP']
        self.spsession_cli_shell = ApplianceSession(self.sps[0])
        self.spsession_cli_shell_1= ApplianceSession(self.sps[1])


    def download_file(self,san_1,san_2,bvi):
        self.step.genStep("Download a file(san_cert)")
        wget_file = '/usr/bin/wget -t 1 --no-check-certificate --secure-protocol=SSLv3'

        applianceCliToShell(self.spsession_cli_shell)
        self.spsession_cli_shell.execute("/bin/rm -f %s" % (san_2))
        self.spsession_cli_shell.execute("%s --bind=%s %s -O %s" % (wget_file,bvi, san_1, san_2))
        self.spsession_cli_shell.execute("/bin/ls %s" % (san_2))
        applianceShellToCli(self.spsession_cli_shell)


    def test_SslProxyPrepare(self):
        self.step.genStep("Configure routes on Branch appliance so we can copy certs and keys")
        self.step.genStep("Configure routes on SP1 to get files from linuxgen2")
        self.step.genStep("Build the subnet for the route,Label:outip")
        subnet= re.sub(r'\.(\d+)$', ".0",self.auto5tgb_eth1)
        gw=self.wanem1_ip
        self.spsessions[0].execute("ip route %s /24 %s" %(subnet,gw))

        self.step.genStep("Configure Branch appliance")
        self.step.genStep("Configure ssl proxy on appliance with the certificates and keys")
        sp1_bvi=self.auto5spa_bvi0
        self.step.genStep("Figure out what IP address to use in the URL,Label:outip")
        outip1=re.sub(r'\.(\d+)$', ".101",self.auto5tgb_eth1)
        self.step.genStep("Set some convenience variables")
        tmpcerts='/tmp/certs'
        wget='/usr/bin/wget -t 1 -l 1'
        url='https://%s/pki/root_ca'%(outip1)
        san_cert='/tmp/certs/serversan.crt'
        san_cert_url='https://%s/pki/root_ca/serversan.crt'%(outip1)
        san_key='/tmp/certs/serversan.key'
        san_key_url='https://%s/pki/root_ca/serversan.key'%(outip1)

        self.step.genStep("Download web host certificate and the keys")
        applianceCliToShell(self.spsession_cli_shell)
        self.spsessions[0].execute("ls -d /var/opt/tms/ssl")
        self.spsessions[0].execute("/bin/rm -rf %s"%(tmpcerts))
        self.spsessions[0].execute("/bin/mkdir -p %s"%(tmpcerts))
        self.spsessions[0].execute("%s --no-check-certificate -r -nd -P %s --bind=%s %s"%(wget,tmpcerts,sp1_bvi,url))
        applianceShellToCli(self.spsession_cli_shell)

        self.download_file(san_cert_url,san_cert,sp1_bvi)
        self.download_file(san_key_url,san_key,sp1_bvi)


        self.step.genStep("Install certificates and keys")
        self.spsessions[0].execute("ssl host-certificate delete all")
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-3des-sha1.crt key-file %s/web-ssl-rsa-3des-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-aes128-sha1.crt key-file %s/web-ssl-rsa-aes128-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-aes256-sha1.crt key-file %s/web-ssl-rsa-aes256-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-rc4-md5.crt key-file %s/web-ssl-rsa-rc4-md5.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-rc4-sha1.crt key-file %s/web-ssl-rsa-rc4-sha1.key"%(tmpcerts,tmpcerts))

        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-tls-rsa-3des-sha1.crt key-file %s/web-ssl-rsa-3des-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-tls-rsa-aes128-sha1.crt key-file %s/web-ssl-rsa-aes128-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-tls-rsa-aes256-sha1.crt key-file %s/web-ssl-rsa-aes256-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-tls-rsa-rc4-md5.crt key-file %s/web-ssl-rsa-rc4-md5.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/web-tls-rsa-rc4-sha1.crt key-file %s/web-ssl-rsa-rc4-sha1.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("ssl host-certificate install cert-file %s/serversan.crt key-file %s/serversan.key"%(tmpcerts,tmpcerts))
        self.spsessions[0].execute("write memory")

        self.step.genStep("Configure HQ appliance")
        self.step.genStep("Configure ssl proxy on appliance with the certificates and keys")
        sp2_bvi = self.auto5spb_bvi0
        self.step.genStep("Figure out what IP address to use in the URL,Label:outip")
        outip1 = re.sub(r'\.(\d+)$', ".101",self.auto5tgb_eth1)
        self.step.genStep("Set some convenience variables")
        tmpcerts = '/tmp/certs'
        wget = '/usr/bin/wget -t 1 -l 1'
        url = 'https://%s/pki/root_ca' % (outip1)
        san_cert = '/tmp/certs/serversan.crt'
        san_cert_url = 'https://%s/pki/root_ca/serversan.crt' % (outip1)
        san_key = '/tmp/certs/serversan.key'
        san_key_url = 'https://%s/pki/root_ca/serversan.key' % (outip1)

        self.step.genStep("Download web host certificate and the keys")
        applianceCliToShell(self.spsession_cli_shell_1)
        self.spsessions[1].execute("ls -d /var/opt/tms/ssl")
        self.spsessions[1].execute("/bin/rm -rf %s" % (tmpcerts))
        self.spsessions[1].execute("/bin/mkdir -p %s" % (tmpcerts))
        self.spsessions[1].execute("%s --no-check-certificate -r -nd -P %s --bind=%s %s" % (wget, tmpcerts, sp2_bvi, url))

        self.download_file(san_cert_url, san_cert, sp2_bvi)
        self.download_file(san_key_url, san_key, sp2_bvi)
        applianceShellToCli(self.spsession_cli_shell_1)

        self.step.genStep("Install certificates and keys")
        self.spsessions[1].execute("ssl host-certificate delete all")
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-3des-sha1.crt key-file %s/web-ssl-rsa-3des-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-aes128-sha1.crt key-file %s/web-ssl-rsa-aes128-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-aes256-sha1.crt key-file %s/web-ssl-rsa-aes256-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-rc4-md5.crt key-file %s/web-ssl-rsa-rc4-md5.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-ssl-rsa-rc4-sha1.crt key-file %s/web-ssl-rsa-rc4-sha1.key" % (tmpcerts, tmpcerts))

        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-tls-rsa-3des-sha1.crt key-file %s/web-ssl-rsa-3des-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-tls-rsa-aes128-sha1.crt key-file %s/web-ssl-rsa-aes128-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-tls-rsa-aes256-sha1.crt key-file %s/web-ssl-rsa-aes256-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-tls-rsa-rc4-md5.crt key-file %s/web-ssl-rsa-rc4-md5.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/web-tls-rsa-rc4-sha1.crt key-file %s/web-ssl-rsa-rc4-sha1.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("ssl host-certificate install cert-file %s/serversan.crt key-file %s/serversan.key" % (tmpcerts, tmpcerts))
        self.spsessions[1].execute("write memory")
        time.sleep(1)



    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
