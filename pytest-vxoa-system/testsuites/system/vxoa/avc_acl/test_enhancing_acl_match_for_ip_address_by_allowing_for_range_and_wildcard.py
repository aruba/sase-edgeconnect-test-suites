import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_test,
    pytest.mark.avc_acl,
    pytest.mark.enhancing_acl_match_for_ip_address_by_allowing_for_range_and_wildcard
]
class EnhancingAclMatchForIpAddressByAllowingForRangeAndWildcard(FlowsHelpers,TestCase):
    """
    We are further enhancing the ACL match for IP Address, with the following changes:
    the assumptions:
    1.When using Range or Wildcard, IPv4 address must be specified in the
4 octets format separated by the dot notation, for example, A.B.C.D

    2.Range is specified using dash, for example 128-129

    3.Wildcard is specified as *

    4.Range and Wildcard can be mixed and used in in any octet individually,
for example 10.136-137.*.64-95

    5.Wildcarding can only be used exclusively when defining an octet, for
example 10.13*.*.64-95 is not supported.
Instead user must specify this using range as 10.130-139.*.64-94

    6.CIDR and (Range or Wildcard) are mutually exclusive. That is for example
either <redacted-ip>/24 OR <redacted-ip>-127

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
        self.wanem = createWanemCliSession()
        self.spa_bvi0=self.tb_para['SP1_APPIP']
        self.spb_bvi0=self.tb_para['SP2_APPIP']
        self.sp1_cli_lan0=self.drive_data['sp1_cli_lan0'][0]
        self.auto5tga_eth1 = self.drive_data['auto5tga_eth1'][0]
        self.auto5tgb_eth1 = self.drive_data['auto5tgb_eth1'][0]
        self.gmsrest = GmsRest()


    def test_EnhancingAclMatchForIpAddressByAllowingForRangeAndWildcard(self):
        self.step.genStep("When using Range or Wildcard, IPv4 address must be specified in the 4 octets format separated by the dot notation, for example, A.B.C.D")
        self.spsessions[0].execute("access-list a1 20 permit matchstr either_ip:10.130.10")

        self.step.genStep("Range is specified using dash, for example 128-129")
        self.spsessions[0].execute(("access-list a1 30 permit matchstr either_ip:" + lab_credentials.get('ip_2306') + "-129"))

        self.step.genStep("Wildcard is specified as *")
        self.spsessions[0].execute("access-list a1 40 permit matchstr either_ip:10.130.10.*")

        self.step.genStep("Range and Wildcard can be mixed and used in in any octet individually,for example 10.136-137.*.64-95")
        self.spsessions[0].execute("access-list a1 50 permit matchstr either_ip:10.136-137.*.64-95")

        self.step.genStep("Wildcarding can only be used exclusively when defining an octet,for example 10.13*.*.64-95 is not supported.")
        self.step.genStep("Instead user must specify this using range as 10.130-139.*.64-94")
        self.spsessions[0].execute("access-list a1 60 permit matchstr either_ip:10.13*.*.64-95")

        self.spsessions[0].execute("access-list a1 70 permit matchstr either_ip:10.130-139.*.64-94")

        self.step.genStep(("CIDR and (Range or Wildcard) are mutually exclusive.That is for example either " + lab_credentials.get('ip_3021') + "/24 OR " + lab_credentials.get('ip_3022') + "-127"))
        self.spsessions[0].execute(("access-list a1 80 permit matchstr either_ip:" + lab_credentials.get('ip_3021') + "/24"))

        self.spsessions[0].execute(("access-list a1 90 permit matchstr either_ip:" + lab_credentials.get('ip_3022') + "-127"))
        output1=self.spsessions[0].execute("show access-list")
        assert_true("20 perm either_ip:10.130.10" in output1)
        assert_true(("30 perm either_ip:" + lab_credentials.get('ip_2306') + "-129") in output1)
        assert_true("40 perm either_ip:10.130.10.*" in output1)
        assert_true("50 perm either_ip:10.136-137.*.64-95" in output1)
        assert_true("60 perm either_ip:10.13*.*.64-95" in output1)
        assert_true("70 perm either_ip:10.130-139.*.64-94" in output1)
        assert_true(("80 perm either_ip:" + lab_credentials.get('ip_3021') + "/24") in output1)
        assert_true(("90 perm either_ip:" + lab_credentials.get('ip_3022') + "-127") in output1)
        time.sleep(1)

        self.step.genStep("configure Source IP/Subnet")
        self.spsessions[0].execute(("access-list a1 20 permit matchstr src_ip:" + lab_credentials.get('ip_2305') + "/24,dst_ip:" + lab_credentials.get('ip_2307') + "/24"))
        self.spsessions[0].execute(("access-list a1 30 permit matchstr src_ip:" + lab_credentials.get('ip_2305') + ",dst_ip:" + lab_credentials.get('ip_2307')))
        time.sleep(1)


    def tearDown(self):
        try:
            self.step.genStep("Restore changes.")
            clearAllTgInfos(self.tgs)
            self.spsessions[0].execute("no access-list a1")
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
