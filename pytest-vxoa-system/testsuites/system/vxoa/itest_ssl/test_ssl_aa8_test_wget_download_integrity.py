import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslTestWgetDownloadIntegrity
]
class SslTestWgetDownloadIntegrity(FlowsHelpers,TestCase):
    """
    itest,ssl/ssl_test_wget_download_integrity
    author: wwei
    VXOA-43799:
    File pool for testing,sizes are in KB,
    Run SSLv3 test download,
    Run TLSv1 test download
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
        self.step.genStep("Copy digests to /tmp/ssl_test/digest directory")
        dir = "/tmp/ssl_test/digest"
        url = "https://web-ssl-rsa-rc4-md5/digest"
        wget = "/tools/bin/ssl_wget -r -t1 -l 1 -nd -P %s --no-check-certificate" % (dir)
        rm = "/bin/rm -f"
        junk = "%s/*.gif %s/index*" % (dir, dir)
        self.step.genStep("Download digests")
        self.tga.execute("%s -r %s/*" % (rm, dir))
        self.tga.execute("%s %s" % (wget, url))
        self.tga.execute("%s %s" % (rm, junk))

    def prepare_test_files(self,size_min,size_max):
        self.step.genStep("Generate files for testing")
        gen='/tools/bin/ssl_genfile.sh'
        size=size_min
        while size<size_max:
            file="%sk"%(size)
            self.tgb.execute("%s %s %s"%(gen,file,size))
            size=size+1
        self.step.genStep("Copy digests for all the files to the client")
        self.copy_digests()

    def download_files(self,arg1,arg2,arg3):
        self.step.genStep("Download file,check integrity and verify second-pass time vs,first-pass time")
        self.step.genStep("Download test file")
        proto=arg1
        name=arg2
        url=arg3
        file="tmp/ssl_test/files/%s"%(name)
        digest="/tmp/ssl_test/digest/%s.md5"%(name)
        ca="/tmp/ssl_test/ca.crt"
        wget="/tools/bin/ssl_wget -t 1 --ca-certificate=%s --secure-protocol=%s"%(ca,proto)
        md5="/usr/bin/md5sum"
        self.step.genStep("Download")
        self.tga.execute("%s %s -O %s"%(wget,url,file))
        self.step.genStep("Verify file integrity")
        self.tga.execute("%s -c %s"%(md5,digest))
        self.step.genStep("Remove the downloadde file")
        self.tga.execute("/bin/rm -f %s"%(file))


    def test_SslTestWgetDownloadIntegrity(self):
        self.step.genStep("File pool for testing,sizes are in KB")
        size_min=1
        size_max=101
        self.step.genStep("Run SSLv3 test download")
        server=['web-ssl-rsa-rc4-md5','web-ssl-rsa-rc4-sha1','web-ssl-rsa-3des-sha1','web-ssl-rsa-aes128-sha1','web-ssl-rsa-aes256-sha1']
        for server_param1 in server:
            self.prepare_test_files(size_min, size_max)
            size = size_min
            while size < size_max:
                file = '%sk' % (size)
                url = "https://%s/files/%s" % (server_param1,file)
                self.download_files('SSLv3',file,url)
                size=size+1

        self.step.genStep("Run TLSv1 test download")
        server=['web-tls-rsa-rc4-md5','web-tls-rsa-rc4-sha1','web-tls-rsa-3des-sha1','web-tls-rsa-aes128-sha1','web-tls-rsa-aes256-sha1']
        for server_param2 in server:
            self.prepare_test_files(size_min,size_max)
            size=size_min
            while size<size_max:
                file='%sk'%(size)
                url="https://%s/files/%s"%(server_param2,file)
                self.download_files("TLSv1",file,url)
                size=size+1
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
