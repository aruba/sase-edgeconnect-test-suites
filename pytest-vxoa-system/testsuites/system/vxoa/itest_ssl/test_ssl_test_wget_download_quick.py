import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_itest,
    pytest.mark.itest_ssl,
    pytest.mark.SslTestWgetDownloadQuick
]
class SslTestWgetDownloadQuick(FlowsHelpers,TestCase):
    """
    VXOA-43801:Connect to client-side traffic generator,Run SSLv3 test download,
    Run TLSv1 test download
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



    def copy_digests(self):
        self.step.genStep("Copy digests to /tmp/ssl_test/digest directory")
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
        self.tgb.execute("%s 25k 25"%(gen))
        self.tgb.execute("%s 25m 25000"%(gen))

    def prepare_test_files(self):
        self.generate_test_files()
        self.copy_digests()

    def download_file(self,arg1,arg2,arg3):
        self.step.genStep("Download file,check integrity and verify second-pass time vs. first-pass time")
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
        date="/bin/date \"+%s\""
        start1=self.tga.execute("%s"%(date))
        self.tga.execute("%s %s -O %s"%(wget,url,file))
        end1=self.tga.execute("%s"%(date))
        pass1=int(end1)-int(start1)
        pass1str=self.tga.execute("echo \"Download 1 time: %s seconds\""%(pass1))
        self.tga.execute("%s -c %s"%(md5,digest))

        self.step.genStep("Second pass download")
        self.step.genStep("Remove the downloaded file")
        self.tga.execute("/bin/rm -f %s"%(file))
        start2=self.tga.execute("%s"%(date))
        self.tga.execute("%s %s -O %s" % (wget, url, file))
        end2 = self.tga.execute("%s" % (date))
        pass2 = int(end2) - int(start2)
        pass2str = self.tga.execute("echo \"Download 2 time: %s seconds\"" % (pass2))
        self.tga.execute("%s -c %s" % (md5, digest))

        self.step.genStep("Remove the downloaded file")
        self.tga.execute("/bin/rm -f %s"%(file))
        self.step.genStep("Validate second pass time vs.first pass to see if the Network Memory is working")
        self.step.genStep("Only do this for downloads which first pass takes at least 10 seconds")
        expected_pass1=pass1/2
        if expected_pass1>10:
            diff=expected_pass1-pass2
            assert_true(diff>1)


    def test_SslTestWgetDownloadQuick(self):
        self.step.genStep("Run SSLv3 test download")
        server=['web-ssl-rsa-rc4-sha1','web-ssl-rsa-aes128-sha1']
        file=['25k','25m']
        for server_param in server:
            self.prepare_test_files()
            for file_param in file:
                url="https://%s/files/%s"%(server_param,file_param)
                self.download_file('SSLv3',file_param,url)

        self.step.genStep("Run TLSv1 test download")
        server=['web-tls-rsa-rc4-md5','web-tls-rsa-aes256-sha1']
        for server_param in server:
            self.prepare_test_files()
            for file_param in file:
                url="https://%s/files/%s"%(server_param,file_param)
                self.download_file('TLSv1',file_param,url)
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            closeWanemCliSession(self.wanem)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
