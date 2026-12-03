import copy
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import ipaddress
from templates.vxoa.system_vxoa_bgp_vrf_temp import SystemVxoaBGPvrf

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.oro_oto_spirent,
    pytest.mark.test_vxoa_tc_47_oro_oto_spirent_verify_500bgp_routes_BGW_to_EC
]
class testVxoaTc47OAPBgpBgw2EcVerify500routes(SystemVxoaOroOtoTemp, TestCase):
    """
    Automation of ORO/OTO feature using CLI show command based verifications and validations
    author:     ddaneswari

    Topology:
     _________

                                               +-----------------------------------------------------------------------------------------+
 +-------+            +--------+               |                               +----------------------------------------------+          |            +----------+         +---------+
 | VR1   +----OSPF ---+ ECXS1  +----------------                               |       ARUBA CENTRAL Instance on Workspace    |          +------------|  Aruba   +---OSPF--+  VR5    |
 +-------+            +--------+               |                               +----------------------------------------------+          |            |  BGW-1   |         |         |
                                               |                                                                                         |            +----------+         +---------+
                                               |                                         +-----------------------------+                 |
                                               |  +---------------------+                |            OTO              |                 |
                                               |  |   ORCHESTRATOR      |                |                             |                 |
                                               |  |                     |                +-----------------------------+                 |
                                               |  +---------------------+                                                                |
+--------+            +--------+               |                                         +------------------------------+                |
|  VR4   +---BGP------+  ECM   +---------------|                                         |                              |                |           +------------+          +---------+
+--------+            +--------+               |                                         |             ORO              |                +-----------| Aruba BGW-2+---BGP----+  STCv4   |
                                               |                                         +------------------------------+                |           +------------+          +---------+
                                               |                                                                                         |
                                               +-----------------------------------------------------------------------------------------+


    Testcase:Advertise 500 BGP routes from ORO to EC(hub) &
            verify ORO receives these route and redistributes them to ECs

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")
        self.custom_prompt = r'\(\S+\) \*?\#'
        self.vrs = createAllVRInfo()
        self.ip_subnet_list = self.ecxs1_hub1_prefix + self.ecm_hub2_prefix
        self.exp_routes = 500

    def test_vxoa_tc_47_oro_oto_spirent_verify_500bgp_routes_BGW_to_EC(self):
        self.step.genInfo("Already BGW are cofigured with BGP running on ASN 600")
        self.step.genInfo("So configuring OSPF on spirent connected to BGW2")
        self.spirentConfiguration()
        self.step.genInfo(" Wait for  30  seconds for Spirent configuration to Settle")
        time.sleep(30)

        self.config_spirent_bgp_inject_routes(stcv="v4", chasis_index=3, routes_count=self.exp_routes)

        self.step.genInfo(" Wait for  150  seconds")
        time.sleep(150)
        start_ip = str(ipaddress.ip_address(self.drive_data["stc_v4_bgp_start_ip"][0]))
        prefix_list = [f"{start_ip}/32"]
        for i in range(1, self.exp_routes):
            prefix_list.append(f"{str(ipaddress.ip_address(prefix_list[-1].split('/')[0]) + 1)}/32")

        # verify BGW routes
        self.step.genStep("Verify OAP Routes on ECs, OAP routes should have Learnt through ORO ")
        self.step.genInfo("\n\n\t\t BGW ----> ORO -----> [OSPF routes] EC \n")
        self.step.genInfo("=========================================================")
        #self.verify_subnet(self.sps[0], "<redacted-ip>/32", route_type='oap_bgp')
        for ec in [self.sps[0], self.sps[1]]:
            self.verify_subnet(ec, prefix_list, route_type='oap_bgp')

    def tearDown(self):
        self.step.genStep("TC 38 : Testcase TearDown")
        if self.stc_flag:
            self.step.genStep("teardown: Disconnecting Spirent")
            self.disconnectSpirent()