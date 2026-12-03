import pytest
import time

from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_02_verify_wan_rx_dscp_for_dscp_marked_flow_on_passthrough_shaped_tunnel
]
class TestVerifyWanRxDscpForDscpMarkedFlowOnPassthroughShapedTunnel(FlowsHelpers, TestCase):
    """
    VXOA-62049: TE-942/VXOA-52819 Verify WAN RX DSCP on the flow detail for DSCP Marked flow on passthrough shaped tunnel.
    Topology: tga1---ecva----ecvb---tgb1
    Steps:
    1) Configure route-policy (100) on ECVA to egress the selected flow on an overlay PT-shaped tunnel.
    2) Configure QoS policy (40) on ECVA, for the selected flow, with both LAN QoS and wan QoS as Trust-LAN.
    3) Configure QoS policy on ECVB, with Trust-LAN for both wan and LAN and does not do any DSCP changes for ICMP reply.
    4) Ping from TGA1 to TGB1, with DSCP of "EF"
    5) Verify if "WAN RX DSCP", "WAN RX DSCP" fields are showing 'ef' or not and also verify WAN routing is having pass-through tunnel.
    author: npadala
    """

    def init(self):
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.ips = [self.tb_para['TG1_DPIP'], self.tb_para['TG2_DPIP']]
        self.gmsrest = GmsRest()
        self.deployment_sp_a = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.label_id = None
        for intfc in self.deployment_sp_a['modeIfs']:
            if (intfc['ifName'] == 'wan0') or (intfc['ifName'] == "twan0"):
                self.label_id = intfc['applianceIPs'][0]['label']
        self.wan_label = [x for x in self.deployment_sp_a['sysConfig']['ifLabels']['wan'] if x['id'] == self.label_id][0]['name']
        #self.passthroughName = 'Passthrough_%s_wan0' % self.wan_label
        if self.tb_para['testbed_type'] == 'hardware':
            self.passthroughName = 'Passthrough_%s_twan0' % self.wan_label
        else:
            self.passthroughName = 'Passthrough_%s_wan0' % self.wan_label
        self.passthroughAliasName = self.getPassthroughAliasName(self.passthroughName)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init()
        self.gmsrest.removeApplyOverlay()
        self.configSubnetSharing()
        list(map(lambda x: deleteQoSPolicies(x), self.spsessions))
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        time.sleep(30)
        list(map(lambda x: self.configQosPolicy(x), self.spsessions))
        self.configRoutePolicy(self.spsessions[0], self.passthroughAliasName)
        time.sleep(60)
        self.step.genStep("delete tunnels")
        deleteTunnel(self.spsessions)
        deleteTunnel(self.spsessions)

    def getPassthroughAliasName(self, passthrough_name):
        ret = self.spsessions[0].execute("show tunnel %s" % passthrough_name)
        aliasName = re.findall(r'Tunnel %s\((\S+)\)' % passthrough_name, ret)[0]
        return aliasName

    def configQosPolicy(self, sp_sess):
        self.step.genStep('Add QoS policy on %s: Match criteria - protocol: icmp, LAN QoS: trust-lan, WAN QoS: trust-lan' % sp_sess.hostname)
        sp_sess.execute('qos-map map1 40 match matchstr protocol:icmp')
        sp_sess.execute('qos-map map1 40 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configRoutePolicy(self, sp_sess, passthroughAliasName):
        self.step.genStep('Add Route policy on %s: Match criteria - protocol: icmp, set actions - destination: %s, Fallback: Passthrough' % (sp_sess.hostname, self.passthroughName))
        sp_sess.execute('route-map map1 100 match matchstr protocol:icmp')
        sp_sess.execute('route-map map1 100 set tunnel %s if-down pass-through' % passthroughAliasName)
        time.sleep(3)

    def configSubnetSharing(self, status='enable'):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def test_02_VerifyWanRxDscpForDscpMarkedFlowOnPassthroughShapedTunnel(self):
        self.step.genStep('Send traffic from tg_a to tg_b with dscp code ef')
        self.tgs[0]['tgsess'].execute('ping %s -Q 0XB8 &' % self.ips[1])
        time.sleep(30)
        sp_a_flow_detail = self.getFlowDetailRestByIPOthers(col=17, val='0', ips=self.ips, other_app="no")['General']
        sp_b_flow_detail = self.getFlowDetailRestByIPOthers(col=17, val='0', ips=self.ips, other_app="yes")['General']
        exp_wan_routing_sp_a = self.passthroughName
        self.step.genInfo("Expected values for the WAN routing, WAN TX DSCP, WAN RX DSCP on the flow detail on %s are: %s, ef (ecn:0), ef (ecn:0); actual values are: %s, %s, %s" % (
            self.sps[0]['name'], exp_wan_routing_sp_a, sp_a_flow_detail['Route']['WAN routing'], sp_a_flow_detail['QoS']['WAN TX DSCP'], sp_a_flow_detail['QoS']['WAN RX DSCP']))
        self.step.genInfo("Expected values for WAN TX DSCP, WAN RX DSCP on the flow detail on %s are: ef (ecn:0), ef (ecn:0); actual values are: %s, %s" % (
                self.sps[1]['name'], sp_b_flow_detail['QoS']['WAN TX DSCP'], sp_b_flow_detail['QoS']['WAN RX DSCP']))
        assert_true(exp_wan_routing_sp_a in sp_a_flow_detail['Route']['WAN routing'] and sp_a_flow_detail['QoS']['WAN TX DSCP'] == 'ef (ecn:0)' and sp_a_flow_detail['QoS']['WAN RX DSCP'] == 'ef (ecn:0)')
        assert_true(sp_b_flow_detail['QoS']['WAN TX DSCP'] == 'ef (ecn:0)' and sp_b_flow_detail['QoS']['WAN RX DSCP'] == 'ef (ecn:0)')

    def tearDown(self):
        try:
            self.tgs[0]['tgsess'].execute('killall ping6')
            self.tgs[0]['tgsess'].execute('killall ping')
            clearAllTgInfos(self.tgs)
            list(map(lambda x: deleteQoSPolicies(x), self.spsessions))
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
