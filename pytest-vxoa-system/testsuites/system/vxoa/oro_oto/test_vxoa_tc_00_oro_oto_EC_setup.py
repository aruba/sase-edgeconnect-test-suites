import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.testcases_31_to_44,
    pytest.mark.test_vxoa_tc_00_oro_oto_EC_setup,
    pytest.mark.oro_oto_mini_reg
]

class testVxoaTc00OroOtoEcSetup(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):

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
            Bring up ORO/OTO Setup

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
        self.subshare_rtmap_default_old ={'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}}, '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'bgp'}}, '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}

    def test_vxoa_tc_00_oro_oto_EC_setup(self):
        self.step.genStep("Set up OTO and ORO")

        self.setupDeploymentPage()

        for label in self.wan_labels[5:]:
            self.create_label(name=label)
        self.create_loopback_orch()
        self.arubaNetworkingCentral(config=True)
        self.configHub([self.nepks[0],self.nepks[3]])

        for i in range(4):
            self.update_deployment_profile_vrf(self.sps[i], interfaces=[self.dep_interfaces[3]], labels=[self.lan_labels[1]], label_update=True)
            self.update_deployment_profile_vrf(self.sps[i], interfaces=self.dep_interfaces[:2], labels=self.wan_labels[5:], label_update=True)
            time.sleep(10)

        self.enableSubnetSharing_sps(self.sps)

        self.subshare_rtmap_default={
                                    'default_rtmap_to_subsh': {
                                             'map_type': 'subshare-out',
                                             'self': 'default_rtmap_to_subsh',
                                             'prio': {
                                                 '20': {
                                                     'set': {'action': 'permit'},
                                                     'match': {'src_proto': 'oap-static'},
                                                     'gms_marked': False,
                                                     'enabled': True
                                                 },
                                                 '30': {
                                                     'set': {'action': 'permit'},
                                                     'match': {'src_proto': 'oap-direct'},
                                                     'gms_marked': False,
                                                     'enabled': True
                                                 },
                                                 '40': {
                                                     'set': {'action': 'permit'},
                                                     'match': {'src_proto': 'oap-ospf'},
                                                     'gms_marked': False,
                                                     'enabled': True
                                                 },
                                                 '50': {
                                                     'set': {'action': 'permit'},
                                                     'match': {'src_proto': 'oap-bgp'},
                                                     'gms_marked': False,
                                                     'enabled': True
                                                 },
                                                 '65505': {
                                                     'comment': '',
                                                     'set': {'action': 'permit'},
                                                     'self': 65505,
                                                     'enabled': True,
                                                     'gms_marked': False,
                                                     'match': {'src_proto': 'local'}
                                                 },
                                                 '65535': {
                                                     'comment': '',
                                                     'set': {'action': 'permit'},
                                                     'self': 65535,
                                                     'enabled': True,
                                                     'gms_marked': False,
                                                     'match': {'src_proto': 'bgp'}
                                                 },
                                                 '65525': {
                                                     'comment': '',
                                                     'set': {'action': 'permit'},
                                                     'self': 65525,
                                                     'enabled': True,
                                                     'gms_marked': False,
                                                     'match': {'src_proto': 'ospf'}
                                                 }
                                             }
                                    }
        }

        for i,v in enumerate(self.sps):
            self.step.genStep('Configure subnet share routemap on appliance: {}'.format(v['name']))
            self.ConfigureSubnetShareRoutemap(i,self.subshare_rtmap_default)

        self.configureOverlay()

        for i in range(15):
            self.step.genInfo("Wait for %s seconds - for all gRPC connections to come up " % (300 - i * 20))
            time.sleep(20)

        # for i in range(25):
        #     self.step.genInfo("Wait for %s seconds - for tunnels to come up " % (500 - i * 20))
        #     time.sleep(20)
        #
        # for sp in self.sps[:2]:
        #     self.step.genStep("Checking OTO tunnel status on %s " % sp['name'])
        #     result = self.getSpTunnels(sp)
        #     self.oto_tunnels_count = 0
        #     for key, val in result.items():
        #         if 'oto' in key and (self.wan_labels[5] or self.wan_labels[6] in val['alias']):
        #             self.oto_tunnels_count += 1
        #             assert_equal('up', val['admin'])
        #             assert_equal('ipsec_oto', val['mode'])
        #             assert_equal('Up - Active', val['status'])
        #     assert_equal(self.exp_oto_tunnels, self.oto_tunnels_count,
        #                  "OTO Tunnels Expected %s ! = %s Actual ,"
        #                  "Setup FAIL :On %s Either is Tunnel is down or not configured"
        #                  % (self.exp_oto_tunnels, self.oto_tunnels_count , sp['name']))
        #
        # for i in range(4):
        #     self.step.genStep("Checking rest of tunnel status on %s " % sp['name'])
        #     self.check_tunnel_status(sp=self.sps[i], expected_oper_status='Up')
        #
        # self.step.genStep("Completed all the setup steps , waiting for 20 seconds before exit")
        # time.sleep(20)

    def tearDown(self):
        self.step.genStep(" TC 1: Testcase TearDown")
