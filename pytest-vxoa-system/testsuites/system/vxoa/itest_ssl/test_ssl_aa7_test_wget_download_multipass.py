import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslTestWgetDownloadMultipass
]
class SslTestWgetDownloadMultipass(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_test_wget_download_multipass
    VXOA-43800:
    Connect to client-side traffic generator,
    Run 1st pass only once-protocol/cipher don't matter
    Run SSLv3 multi-pass download,
    Run TLSv1 multi-pass download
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
        self.auto5tgb_eht1=self.drive_data['auto5tgb_eth1'][0]
        self.auto5tgb_address=self.drive_data['auto5tgb_address'][0]


    def copy_digests(self):
        self.step.genStep("Copy digest to /tmp/ssl_test/digest directory")
        dir="/tmp/ssl_test/digest"
        url="https://web-ssl-rsa-rc4-md5/digest"
        wget="/tools/bin/ssl_wget -r -t 1 -l 1 -nd -P %s --no-check-certificate"%(dir)
        rm="/bin/rm -f"
        junk="%s/*.gif %s/index"%(dir,dir)
        self.step.genStep("Download digests")
        self.tga.execute("%s -r %s/*"%(rm,dir))
        self.tga.execute("%s %s"%(wget,url))
        self.tga.execute("%s %s"%(rm,junk))


    def generate_test_files(self):
        self.step.genStep("Generate files for testing")
        gen="/tools/bin/ssl_genfile.sh"
        rm="/bin/rm -f"
        path="tmp/ssl_test"
        self.step.genStep("Cleanup files from the previous test")
        self.tgb.execute("%s %s/files/*"%(rm,path))
        self.tgb.execute("%s %s/digest/*"%(rm,path))
        self.step.genStep("Generate files for the new test")
        self.tgb.execute("%s 500m 500000"%(gen))

    def prepare_test_files(self):
        self.generate_test_files()
        self.copy_digests()

    def download_file(self,arg1,arg2,arg3):
        self.step.genStep("Download test file")
        proto=arg1
        name=arg2
        url=arg3
        file="/tmp/ssl_test/files/%s"%(name)
        digest="/tmp/ssl_test/digest/%s.md5"%(name)
        ca="/tmp/ssl_test/ca.crt"
        wget="/tools/bin/ssl_wget -t 1 --ca-certificate=%s --secure-protocol=%s"%(ca,proto)
        md5="/usr/bin/md5sum"
        self.step.genStep("First pass download")
        self.tga.execute("%s %s -O %s"%(wget,url,file))
        self.tga.execute("%s -c %s"%(md5,digest))
        self.step.genStep("Remove the download file")
        self.tga.execute("/bin/rm -f %s"%(file))


    def test_SslTestWgetDownloadMultipass(self):
        self.prepare_test_files()
        self.step.genStep("Run 1st pass only once - protocol/cipher don't matter")
        pass_count=3
        server="web-ssl-rsa-rc4-md5"
        test_file="500m"
        url="https://%s/files/%s"%(server,test_file)
        self.download_file('SSLv3',test_file,url)
        self.step.genStep("Run SSLv3 multi-pass download")
        server2=['web-ssl-rsa-rc4-md5','web-ssl-rsa-rc4-sha1','web-ssl-rsa-3des-sha1','web-ssl-rsa-aes128-sha1','web-ssl-rsa-aes256-sha1']
        for server_param in server2:
            url="https://%s/files/%s"%(server_param,test_file)
            i=1
            while i<=pass_count:
                self.download_file('SSLv3',test_file,url)
                i=i+1


        self.step.genStep("Run TLSv1 multi-pass download")
        server3=['web-tls-rsa-rc4-md5','web-tls-rsa-rc4-sha1','web-tls-rsa-3des-sha1','web-tls-rsa-aes128-sha1','web-tls-rsa-aes256-sha1']
        for server_param in server3:
            url="https://%s/files/%s"%(server_param,test_file)
            i=1
            while i<=pass_count:
                self.download_file('TLSv1',test_file,url)
                i=i+1

        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
