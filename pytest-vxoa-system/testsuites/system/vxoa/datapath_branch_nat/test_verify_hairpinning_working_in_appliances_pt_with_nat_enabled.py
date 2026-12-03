import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_hairpinning_working_in_appliances_pt_with_nat_enabled
]
class TestHairpinningWorkingInAppliancesPTWithNATEnabled(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53404:Verify that hairpinning is working between the Ecorg appliances and passthrough tunnel with NAT enabled
    author: Roxanne
    """
    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVA', 'AutoSFW4-ECVB', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tga1', 'tgb1'], 'full')
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]

    def init(self):
        self.src_subnet = self.tga['datapath_ip'] + '/32'
        self.dst_subnet = self.tb_para['wanem2-eth2'] + '/32'
        #self.trans_src = "<redacted-ip>/32"
        self.trans_src = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_hairpinning_working_in_appliances_pt_with_nat_enabled(self):
        self.systemVxoaBranchNatTemp()
        #wanem2
        # ip route add <redacted-ip> via <redacted-ip> dev eth2

    def after(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.removeHubs()

    def configSubnetSharing(self):
        for i in range(3):
            configLocalSubnetsSharing(self.spsessions[i], status='enable')
        time.sleep(10)

    def createTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.tunnel_names = ['to_%s_test' % self.sps_name[1]]
        # set appliance B as hub
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('AutoSFW4-ECVB')][0]['id']
        self.configureHubs()
        self.acl_name = "anything"
        for sess in self.spsessions:
            sess.execute('no access-list %s 10' % self.acl_name)
            sess.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        # peer down: passthrough_mpls
        ol_business = {'name': 'test',
                       'topology': {"topologyType": 2, "hubs": [self.b_ne], "useRegions": False},
                       'wanPorts': {"primary": ['1'], "backup": []},
                       'overlayFallbackOption': 'label_1',
                       'match': {"acl": self.acl_name}
                       }

        ol_id = self.gmsrest.addOverlay(ol_business)
        self.gmsrest.addApplyOverlays(overlayid=ol_id)
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount([self.spsessions[0]], 2, loops=30, interval=15, passthroughinclude=False)

    def configureHubs(self):
        self.step.genStep("Configure hub for appliance.")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, {'id': self.b_ne, 'networkRole': 1})

    def removeHubs(self):
        self.step.genStep("Remove hub for appliance.")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, {'id': self.b_ne, 'networkRole': 0})

    def sendTraffic(self):
        self.abortTraffic()
        assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.tb_para['wanem2-eth2']))
        self.step.genStep("Send ping traffic from tga1 to wanem2.")
        self.step.genInfo(self.tga['tgsess'].execute('nohup ping %s &' % self.tb_para['wanem2-eth2']))
        time.sleep(60)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tga['tgsess'].execute('killall -9 ping')

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.tb_para['wanem2-eth2'], '0', self.sps[0])
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tga['datapath_ip']))
        assert_equal(details['Original IP'], self.tga['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        tx_action = details_all['General']['Route']['Tx Action']
        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[0]))
        assert_equal(tx_action, self.tunnel_names[0])
