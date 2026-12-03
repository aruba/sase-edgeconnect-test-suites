import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.testcases_31_to_44,
    pytest.mark.test_vxoa_tc_01a_oro_oto_verify_oto_tunnels_on_EC,
    pytest.mark.oro_oto_mini_reg
]


class testVxoaTc01aOroOtoVerifyOtoTunnelsOnEC(SystemVxoaOroOtoTemp, SystemVxoaBGPvrf, TestCase):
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
            After Bring up  of ORO/OTO Setup until step 7 , this testcase verifies step 8

                1.Create mpls_mpls and inet_inet labels
                2.Enable loopback Orchestration
                3.Update delployment pages with labels for wan interfaces
                4. Enable Aruba Central Networking on GMS
                5. Configure ECVs as Hubs on the GMS
                6. Create and Apply BIO
                7. Enable Subnet sharing

                8. Check tunnel statuses

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")
        self.exp_oto_tunnels = 4
        self.subshare_rtmap_default_old = {
            'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {
                '65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True,
                          'gms_marked': False, 'match': {'src_proto': 'local'}},
                '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True,
                          'gms_marked': False, 'match': {'src_proto': 'bgp'}},
                '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True,
                          'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}

    def test_vxoa_tc_01a_oro_oto_verify_oto_tunnels_on_EC(self):
        self.step.genStep("Verify OTO Tunnels are coming up on EC after setup")

        for i in range(25):
            self.step.genInfo("Wait for %s seconds - for tunnels to come up " % (500 - i * 20))
            time.sleep(20)

        for sp in self.sps[:2]:
            self.step.genStep("Checking OTO tunnel status on %s " % sp['name'])
            result = self.getSpTunnels(sp)
            self.oto_tunnels_count = 0
            for key, val in result.items():
                if 'oto' in key and (self.wan_labels[5] or self.wan_labels[6] in val['alias']):
                    self.oto_tunnels_count += 1
                    assert_equal('up', val['admin'])
                    assert_equal('ipsec_oto', val['mode'])
                    assert_equal('Up - Active', val['status'])
            assert_equal(self.exp_oto_tunnels, self.oto_tunnels_count,
                         "OTO Tunnels Expected %s ! = %s Actual ,"
                         "Setup FAIL :On %s Either is Tunnel is down or not configured"
                         % (self.exp_oto_tunnels, self.oto_tunnels_count, sp['name']))

        for i in range(4):
            self.step.genStep("Checking rest of tunnel status on %s " % sp['name'])
            self.check_tunnel_status(sp=self.sps[i], expected_oper_status='Up')

        self.step.genStep("Completed verification of OTO Tunnels , waiting for 20 seconds before exit")
        time.sleep(20)

    def tearDown(self):
        self.step.genStep(" TC 1: Testcase TearDown")
