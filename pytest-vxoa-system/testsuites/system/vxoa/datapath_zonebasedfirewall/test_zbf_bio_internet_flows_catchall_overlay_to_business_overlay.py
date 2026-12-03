import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_catchall_overlay_to_business_overlay
]
class TestZbfBioInternetFlowsBusinessOverlayToCatchallOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44393: Send BIO internet traffic from zone Catchall(Overlay) to zone Business(Overlay), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_business):
    Application Ventrilo UDP Port: 3785
    Application Microsoft TCP Port: 4125
    Application Netiq TCP Port: 10116
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG5']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[2]:['a','b'], self.overlays[1]:['b','c']} # Overlay Business2 to spa,spb, Overlay Catchall to spb,spc
        self.ports += list(self.drive_data['ports_business'])
        self.route_priority = '20000'
        #self.route_rx_action = "to_%s_%s-%s" % (self.sps[0]['name'], self.labels[2], self.labels[2])
        self.route_tx_action = None
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[2])
        # self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[2])
        # self.route_internet_flow = 'Yes'
        self.route_internet_flow = None
        self.route_lan_routing = "HAIRPIN1"
        # self.security_priority = '10'
        # self.security_map = '%s to %s (%s_%s)' % (self.zones[3], self.zones[4], self.zone_ids[3], self.zone_ids[4])
        self.security_action = 'Allow'
        self.security_reason = 'Checked by hairpin flow'
        # self.security_reason = 'Policy'
        self.spc_session = ApplianceSession(self.sps[2])
        self.flow_count = 2
        self.internal_subnets = self.drive_data['internal_subnets']

    def addsubnets(self):
        self.step.genStep("Add subnet on spb.")
        self.spb_session.execute("subnet 0.0.0.0/0")
        self.step.genStep("Add subnet on spc.")
        self.spc_session.execute("subnet %s/32 nexthop %s" % (self.tb_params['TG5_DPIP'], self.tb_params['VR1-eth1']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))
        self.spc_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['SP3_APPIP'], self.zone_ids[4]))

        self.spa_session.execute(f"system router rtr1 ip {self.tb_params['ecva-lan0']} label 5")

    def addroutepolicies(self):
        self.spb_session.execute("route-map map1 1000 match acl Overlay_Business2")
        self.spb_session.execute("route-map map1 1000 set auto-opt-overlay 2 if-down pass-through")
        self.spb_session.execute("route-map map1 1100 match acl Overlay_Catchall")
        self.spb_session.execute("route-map map1 1100 set auto-opt-overlay 3 if-down pass-through")

    def restore(self):
        self.deleteCfgSubnets(self.spb_session)
        self.deleteCfgSubnets(self.spc_session)
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))
        self.spc_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['SP3_APPIP'], self.zone_ids[6]))
        self.spa_session.execute(f"no system router rtr1 ip {self.tb_params['ecva-lan0']} label")

    def test_zbf_bio_internet_flows_catchall_overlay_to_business_overlay(self):
        self.setInternalSubnets(self.internal_subnets)
        self.addsubnets()
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        if self.beyond830:
            self.addroutepolicies()
            self.route_priority = '1000'
        time.sleep(15)
        self.sendTraffic()
        self.flow_index = 0
        self.verifyFlowDetail()
        self.abortTraffic()
        time.sleep(30)
        self.sendTraffic()
        self.flow_index = 1
        self.route_priority = '20001'
        if self.beyond830:
            self.route_priority = '1100'
        self.route_internet_flow = 'Yes'
        self.route_rx_action = "None"
        # self.route_rx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.route_tx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.route_lan_routing = "HAIRPIN2"
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[3], self.zones[4], self.zone_ids[3], self.zone_ids[4])
        self.security_reason = 'Policy'
        self.verifyFlowDetail()
        self.abortTraffic()
