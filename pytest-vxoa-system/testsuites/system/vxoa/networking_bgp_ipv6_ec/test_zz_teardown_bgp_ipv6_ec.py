import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_bgp_ipv6_bw_ec_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_ipv6_ec,
    pytest.mark.test_zz_teardown_bgp_ipv6_ec
]
class test_zz_teardown_bgp_ipv6_ec(system_vxoa_bgp_ipv6_bw_ec_temp, TestCase):
    """
    Teardown testcase for BGP IPv6 bw ECs.

    Testbed: FWZSelfGenRegressionTestBed
    Category/group: Routing
    Feature: BGP IPv6
    CFD/TestEscape: TE-1255
    author: selvarajan
    Steps:
        1. Remove applied overlay.
        2. Disable BFD globally
        3. Restore ECVA and ECVB appliances deployment from init conf.
    """
    def init(self):
        self.BIO = self.drive_data["BIO"][0]
        self.vr_names = self.drive_data['vrs'][1:7]
        self.vrs = createSpecificVRInfo(self.vr_names)

    def test_zz_teardown_bgp_ipv6_ec(self):
        self.removeBIO()
        self.enable_bfd_globally(self.ecva1, enable=False)
        self.enable_bfd_globally(self.ecva2, enable=False)
        self.step.genStep("Restore deployment for both the appliances using the data from init conf.")
        cmds = ["no system router rtr4"] + [x for x in self.ecva1['init_script'].splitlines() if 'system rout' in x]
        for cmd in cmds: self.ecva1_session.execute(cmd)

        cmds = ["no system router rtr4"] \
               + [x for x in self.ecva2['init_script'].splitlines() if 'system rout' in x]
        for cmd in cmds: self.ecva2_session.execute(cmd)

    def tearDown(self):
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
            self.step.genStep("Close VR sessions.")
            clearAllVRInfo(self.vrs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

