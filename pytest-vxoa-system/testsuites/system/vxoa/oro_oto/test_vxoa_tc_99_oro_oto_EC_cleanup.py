import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_99_oro_oto_EC_cleanup,
    pytest.mark.skip()
]

class testVxoaTc99OroOtoEcCleanup(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):

    """
    Automation of ORO/OTO feature using CLI show command based verifications and validations
    author:     Pavan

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
+--------+            +--------+               |                                         |             ORO              |                +-----------| Aruba BGW-2+---BGP----+  VR6    |
                                               |                                         +------------------------------+                |           +------------+          +---------+
                                               |                                                                                         |
                                               +-----------------------------------------------------------------------------------------+


    Testcase: Configure EC to participate in VPNC role; EC must be "hub", loopback orchestration enable;
            tagged vlan on wan interface; enable "HPE Networking Aruba Central" from orch;
            check Pre-requirements tab for more details
    Test steps:
            Cleanup up ORO/OTO Setup

                1.Delete mpls_mpls and inet_inet labels
                2.Disable loopback Orchestration
                3.Update delployment pages with labels for wan interfaces
                4. Disable Aruba Central Networking on GMS
                5. un Configure ECVs as Hubs on the GMS
                6. Deleter BIO
                7. Restore Subnet sharing o default

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")
        self.subshare_rtmap_default_old ={'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}}, '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'bgp'}}, '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}

    def test_vxoa_tc_99_oro_oto_EC_cleanup(self):
        self.step.genStep("Clean up Testbed , remove any ORO/OTO specific configs")

        self.removeBIO()
        self.create_loopback_orch(remove_all=True)
        self.arubaNetworkingCentral()
        self.unconfigHub([self.nepks[0], self.nepks[3]])

        for i in range(4):
            self.update_deployment_profile_vrf(self.sps[i], interfaces=[self.dep_interfaces[3]], labels=["NoLabel"], label_update=True)
            self.update_deployment_profile_vrf(self.sps[i], interfaces=self.dep_interfaces[:2], labels=["NoLabel","NoLabel"], label_update=True)
            time.sleep(10)

        self.enableSubnetSharing_sps(self.sps,add_local_lan=False, add_local_wan=False)
        for i,v in enumerate(self.sps):
            self.step.genStep('Configure subnet share routemap on appliance: {}'.format(v['name']))
            self.ConfigureSubnetShareRoutemap(i,self.subshare_rtmap_default_old)
        time.sleep(60)

    def tearDown(self):
        self.step.genStep("TC:99 Clean up Testcase TearDown")
