import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.oro_oto,
    pytest.mark.test_vxoa_tc_98_old_tc_30_oro_oto_disable_enable_ArubaNetworkingCentral_verify_oto_tunnels,
    pytest.mark.skip()
]

class testVxoaTc98OldTc30OroOtoDisableEnableArubaNetworkingCentralVerifyOtoTunnels(SystemVxoaOroOtoTemp,SystemVxoaBGPvrf,TestCase):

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


    Testcase: VXOA-77331 - OTO tunnels are not recreated after disable|Eanble "“Enable HPE Aruba Networking Central” in orch

    Supported VXOA version: 9.5
    Feature:                oro, oto
    Keyword:                oro, oto
    Category/Group:         oro_oto
    """

    def init(self):
        self.step.genStep("In testcase init")
        self.exp_oto_tunnels = 4

    def test_vxoa_tc_98_old_tc_30_oro_oto_disable_enable_ArubaNetworkingCentral_verify_oto_tunnels(self):

        self.arubaNetworkingCentral(config=False)
        for i in range(20):
            self.step.genInfo("Wait for %s seconds - for tunnels to GO DOWN " % (200 - i * 10))
            time.sleep(10)

        for sp in self.sps[:2]:
            self.step.genStep("Checking OTO tunnel status on %s " % sp['name'])
            result = self.getSpTunnels(sp)
            self.oto_tunnels_count = 0
            for key, val in result.items():
                if 'oto' in key and (self.wan_labels[5] or self.wan_labels[6] in val['alias']):
                    self.oto_tunnels_count += 1
                    assert_equal('up', val['admin'])
                    assert_equal('ipsec_oto', val['mode'])
                    assert_equal('Down', val['status'])
            assert_equal(self.exp_oto_tunnels, self.oto_tunnels_count,
                         "OTO Tunnels Expected %s ! = %s Actual ,"
                         "FAIL :On %s Either is Tunnel is still UP"
                         % ( self.exp_oto_tunnels, self.oto_tunnels_count, sp['name']))

        self.arubaNetworkingCentral(config=True)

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
                         % ( self.exp_oto_tunnels, self.oto_tunnels_count, sp['name']))

    def tearDown(self):
        self.step.genStep(" TC 30: Testcase TearDown")
        self.step.genStep(" Enable Central on GMS and wait for 120 seconds")
        self.arubaNetworkingCentral(config=True)
        time.sleep(120)
