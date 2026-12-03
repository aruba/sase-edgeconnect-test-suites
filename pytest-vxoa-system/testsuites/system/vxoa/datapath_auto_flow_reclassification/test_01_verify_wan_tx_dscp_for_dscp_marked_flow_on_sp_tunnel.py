import pytest
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_01_verify_wan_tx_dscp_for_dscp_marked_flow_on_sp_tunnel
]
class TestVerifyWanTxDscpForDscpMarkedFlowOnSpTunnel(FlowsHelpers, TestCase):
    """
    VXOA-62048: TE-943/VXOA-56613 Verify WAN TX DSCP on the flow detail for DSCP Marked flow on SP tunnel.
    Topology: tga1---ecva----ecvb---tgb1
    Steps:
    1) Configure BIO with LAN and WAN DSCP both are set to trust-lan.
    2) Apply overlay.
    3) Ping from TGA1 to TGB1, with DSCP of "EF"
    4) Verify if "WAN RX DSCP", "WAN RX DSCP" fields are showing 'ef' or not and also verify WAN routing is having overlay (e.g: to_AUTO3-VXA_Test) tunnel.
    author: npadala
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]
        self.gmsrest = GmsRest()
        self.overlay_name = 'Test'

    def setUp(self):
        self.init()
        self.gmsrest.removeApplyOverlay()
        self.configSubnetSharing()
        list(map(lambda x: deleteQoSPolicies(x), self.spsessions))
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.bio_detail = {"name": self.overlay_name,
                           "match": {
                               "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name},
                           "wanPorts": {"primary": ["1"], "backup": ["2"]},
                           "boostTraffic": False,
                           "overlayFallbackOption": "3",
                           "trafficClass": "1",
                           "lanDscp": "trust-lan",
                           "wanDscp": "trust-lan",
                           "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                              "localBreakout": {"primary": [], "backup": []}}}
        self.step.genStep('Add bio by configuring trust-lan for both LAN DSCP and WAN DSCP.')
        self.ol_id = self.gmsrest.addOverlay(self.bio_detail)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        time.sleep(90)

    def configSubnetSharing(self, status='enable'):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def test_01_VerifyWanTxDscpForDscpMarkedFlowOnSpTunnel(self):
        self.step.genStep('Send traffic from tg_a to tg_b with dscp code ef')
        self.tgs[0]['tgsess'].execute('ping %s -Q 0XB8 &' % self.ips[1])
        time.sleep(30)
        sp_a_flow_detail = self.getFlowDetailRestByIPOthers(col=17, val='0', ips=self.ips, other_app="no")['General']
        sp_b_flow_detail = self.getFlowDetailRestByIPOthers(col=17, val='0', ips=self.ips, other_app="yes")['General']
        exp_wan_routing_sp_a = 'to_%s_%s' % (self.sps[1]['name'], self.overlay_name)
        exp_wan_routing_sp_b = 'to_%s_%s' % (self.sps[0]['name'], self.overlay_name)
        self.step.genInfo("Expected values for the WAN routing, WAN TX DSCP, WAN RX DSCP on the flow detail on %s are: %s, ef (ecn:0), ef (ecn:0); actual values are: %s, %s, %s" % (
            self.sps[0]['name'], exp_wan_routing_sp_a, sp_a_flow_detail['Route']['WAN routing'], sp_a_flow_detail['QoS']['WAN TX DSCP'], sp_a_flow_detail['QoS']['WAN RX DSCP']))
        self.step.genInfo("Expected values for the WAN routing, WAN TX DSCP, WAN RX DSCP on the flow detail on %s are: %s, ef (ecn:0), ef (ecn:0); actual values are: %s, %s, %s" % (
            self.sps[1]['name'], exp_wan_routing_sp_b, sp_b_flow_detail['Route']['WAN routing'], sp_b_flow_detail['QoS']['WAN TX DSCP'], sp_b_flow_detail['QoS']['WAN RX DSCP']))
        assert_true(sp_a_flow_detail['Route']['WAN routing'] == exp_wan_routing_sp_a and sp_a_flow_detail['QoS']['WAN TX DSCP'] == 'ef (ecn:0)' and sp_a_flow_detail['QoS']['WAN RX DSCP'] == 'ef (ecn:0)')
        assert_true(sp_b_flow_detail['Route']['WAN routing'] == exp_wan_routing_sp_b and sp_b_flow_detail['QoS']['WAN TX DSCP'] == 'ef (ecn:0)' and sp_b_flow_detail['QoS']['WAN RX DSCP'] == 'ef (ecn:0)')

    def tearDown(self):
        try:
            self.tgs[0]['tgsess'].execute('killall ping6')
            self.tgs[0]['tgsess'].execute('killall ping')
            clearAllTgInfos(self.tgs)
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays(self.ol_id)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
