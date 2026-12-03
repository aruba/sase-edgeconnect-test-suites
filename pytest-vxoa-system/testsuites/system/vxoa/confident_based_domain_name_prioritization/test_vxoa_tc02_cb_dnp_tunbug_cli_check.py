import pytest
"""
test_vxoa_tc02_cb_dnp_tunbug_cli_check
"""
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc02_cb_dnp_tunbug_cli_check
]
class test_vxoa_tc02_cb_dnp_tunbug_cli_check(SystemConfidenceBasedDNSPrioritizationTemp,
                                             TestCase):
    """
    Verify debug commands Tunbug GZ , Tunbug GN and Tunbug GY Commands display & functionality
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Run tunbug gz command to clear the counters
    2. Do a NS Lookup for domain nithya.example.com
    3. Verify TUNBUG GN command if Domain Name entries are created in DNS Cache
    4. Verify Tunbug GY command if DNS Cache updation Counters incremented by One
    """

    def test_vxoa_tc02_cb_dnp_tunbug_cli_check(self):
        """Verify debug commands Tunbug GZ , Tunbug GN and Tunbug GY Commands display &
        functionality"""
        self.step.genStep("############### Run tunbug gz command to clear the counters ##########"
                          "###################")
        self.spsessions[2].execute("tunbug gz")
        self.step.genStep(" ############################# Display cleared counters ###############"
                          "##############")
        self.spsessions[2].execute("tunbug gy")
        self.step.genStep("################ Do a NS Lookup for domain nithya.example.com #########"
                          "##################")
        self.dm1 = "nithya.example.com"
        out = self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.step.genInfo("NSlookup output : %s " % out)
        self.step.genStep(" ############################# Verify TUNBUG GN command if Domain Name "
                          "entries are updated in DNS Cache #############################")
        self.verifyTunbugGN(self.spsessions[2], self.dm1)
        self.step.genStep(" ############################# Verify Tunbug GY command if DNS Cache"
                          " updation Counters incremented by One #############################")
        self.verifyTunbugGY(self.spsessions[2])
