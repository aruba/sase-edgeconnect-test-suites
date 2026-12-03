import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_17_cc_ipsec_suiteb_preset_none_with_dhgroups
]
class test_vxoa_17_cc_ipsec_suiteb_preset_none_with_dhgroups(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74351
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec-SuiteB Auth
    Supported version: 9.4.x
    Description: IPSec tunnels should work for IPSec Suite B when IKEv2 is selected and IPSec Suite B preset is set to
                None then check DH groups DH- 19-21, 26,27,31 same on both sides
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for the appliance using the appliance tab
        4. From the tunnels tab, under Underlay tunnels click Add Tunnel (fill General tab with the details of the
            tunnel being created the procedure is same as a normal IPsec tunnel)
        5. Create an IPSEC tunnel on the appliance using the end entity certificate
            (details to create in IPSEC tunnel tests)
        6. In the General tab under IPSec Suite B Preset to None from the drop-down menu and select IKEv2 as IKE version
        7. From the IKE tab under Diffie-Hellman Group select a DH group from the drop-down menu
        8. Repeat steps 1-5 on the other appliance and make sure the DH group selected are same on both sides
        9. Check the status of the tunnel
    Expected Result:
        Status of the tunnel should be up for local and remote appliance.
    """
    def init(self):
        self.dh_groups = ["19", "20", "21", "26", "31"]

    def test_vxoa_17_cc_ipsec_suiteb_preset_none_with_dhgroups(self):
        self.step.genStep("Delete existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        for value in self.dh_groups:
            self.step.genStep("Tunnel creation with IPsecSuite-b none and DH-Group {}".format(value))
            self.add_ipsec_tunnel(self.sps, dhgroup=value)
            self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
            for sp in self.spsessions:
                self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)
            self.deleteTunnels(self.sps)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[17] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)