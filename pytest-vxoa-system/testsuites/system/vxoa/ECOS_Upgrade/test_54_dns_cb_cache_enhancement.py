import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from setuptools.dist import assert_string_list

BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test54_dns_cb_cache_enhancement,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_4_7_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0438') + "_100297"), reason='Test disabled for this version')
]
class test54_dns_cb_cache_enhancement(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the feature dns_cb_cache_enhancement.
    author: bharath
    Features: dns_cb_cache_enhancement
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []

    def test54_dns_cb_cache_enhancement(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1','TGB1']
        self.resolv_conf_file = ['/etc/resolv.conf']
        self.step.genStep("DNS server service configured on TGB1")
        self.domain = "skumar-tga4.example.com"
        self.resolved_IP = (lab_credentials.get('ip_1996'))
        self.init()
        nepk = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])

        self.step.genStep("Enable DNS cb Cache Enhancement")
        self.allspsessions[0].execute("dns cache cbcache enable")
        output = self.allspsessions[0].execute("sh dns cache")
        assert_true("Domain confidence based DNS cache mgmt: enabled" in output)

        self.step.genStep("Before update /etc/resolv.conf config:")
        self.tgs[0]['tgsess'].execute("cat %s" % self.resolv_conf_file[0])
        self.tgs[0]['tgsess'].execute("\cp -f %s %s" % (self.resolv_conf_file[0], self.resolv_conf_file[0]+"_bkp"))
        self.step.genStep("Update /etc/resolv.conf file for the TGB1: %s as nameserver" % self.tb_params['TGB1-ETH1'])
        self.tgs[0]['tgsess'].execute("echo nameserver %s > %s" %(self.tb_params['TGB1-ETH1'], self.resolv_conf_file[0]))
        response = self.tgs[0]['tgsess'].execute("nslookup %s" % self.domain)
        match_result = re.search("Name:\\s" + self.domain, response)
        assert_true(match_result is not None, "expected domain name not found as name server")
        assert_true("%s" % self.resolved_IP in response, "expected domain name not resolved to right server")

        output = self.allspsessions[0].execute("tunbug gn")
        assert_true("%s:$K" % self.domain in output, "expected domain name not found in output")

        self.step.genStep("update /etc/resolv.conf with previous config")
        self.tgs[0]['tgsess'].execute("\cp %s %s" % (self.resolv_conf_file[0]+"_bkp", self.resolv_conf_file[0]))

    def tearDown(self):
        self.step.genStep("update /etc/resolv.conf with previous config")
        self.tgs[0]['tgsess'].execute("\cp %s %s" % (self.resolv_conf_file[0]+"_bkp", self.resolv_conf_file[0]))