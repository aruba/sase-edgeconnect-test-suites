import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *

pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ipsec,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_13_cc_ipsec_suiteb_alg_gcm128
]
class test_vxoa_13_cc_ipsec_suiteb_alg_gcm128(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74347
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- EC IPsec-SuiteB Auth
    Supported version: 9.4.x
    Description: Verify the IPSec tunnels between the appliances comes up using the
                 end entity certificates of the appliances.
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Create an end entity certificate in the end entity certificates for the appliance using the appliance tab
        4. From the tunnels tab, under Underlay tunnels click Add Tunnel (fill General tab with the details of the
        tunnel being created the procedure is same as a normal IPsec tunnel)
        5. Create an IPSEC tunnel on the appliance using the end entity certificate (details to create in IPSEC tunnel
         tests)
        6. In the General tab under IPSec Suite B Preset choose GCM-128 from the drop-down menu
        7. Make sure the encryption and authentication algorithms are auto populated in the IKE and IPSEC tabs
        8. Repeat steps 1-5 on the other appliance and make sure the IPSec Suite B Present selected in both
            appliances are same
        9. Check the status of the tunnel
    Expected Result:
        Status of the tunnel should be up for local and remote appliance.
    """
    def test_vxoa_13_cc_ipsec_suiteb_alg_gcm128(self):
        self.step.genStep("Delete existing tunnels on the appliances")
        self.deleteTunnels(self.sps)
        self.add_ipsec_tunnel(self.sps, ipsec_suiteb="gcm128", ipsec_auth="null", ipsec_encrypt="aes128gcm16",
                              ike_auth="sha256", ike_encrypt="aes128", dhgroup="19", pfs_group="19")
        self.step.genInfo("Verifying tunnels are up with end-entity certs on both the appliances")
        for sp in self.spsessions:
            self.tun_cli.verifyTunnelsUpCount(sp, 1, loops=30)

    def tearDown(self):
        try:
            self.step.genInfo("TESTCASE[13] TEARDOWN: Delete tunnels configs on the appliances")
            self.deleteTunnels(self.sps)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)