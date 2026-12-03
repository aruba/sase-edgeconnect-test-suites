import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_interaction_boost_per_overlay,
    pytest.mark.skip()
]
class TestZbfInteractionBoostPerOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43623: check ZFW interaction with boost per overlay

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1', 'TG5']
        self.ports = [self.drive_data['ports_business'][0]]
        self.intf_zone = {'lan0': self.zone_ids[0]}
        self.tunnelUpCount = 8
        self.apply_overlays = {self.overlays[0]: None, self.overlays[1]: None}  # Overlay Business, Catchall
        self.route_priority = '20000'
        # self.route_rx_action = "to_%s_%s-%s" % (self.sps[0]['name'], self.labels[2], self.labels[2])
        # self.route_tx_action = "to_%s_%s-%s" % (self.sps[0]['name'], self.labels[2], self.labels[2])
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[3], self.zone_ids[0], self.zone_ids[3])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.gmsrest = GmsRest()
        self.spc_session = ApplianceSession(self.sps[2])

    def sendTraffic(self):
        self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[0]))
        self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[0])
        self.src_sess.execute("nohup iperf -c %s -p %s -t 1200 > /dev/null &" % (self.dst_ip, self.ports[0]))
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        list(map(lambda x: x['tgsess'].execute("killall -9 ping iperf"), self.tgs))
        self.spb_session.execute("active-flows reset-all")
        time.sleep(3)

    def updateOverlays(self, boosted=True):
        srcSubnet1 = '.'.join(self.tb_params["TG1_DPIP"].split('.')[0:3]) + ".0/24"
        srcSubnet2 = '.'.join(self.tb_params["TG5_DPIP"].split('.')[0:3]) + ".0/24"
        self.gmsrest.updateOverlay('1', {"match":{"overlayAcl":"{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"dst_ip\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (self.overlays[0],srcSubnet1)}, "boostTraffic":boosted})
        self.gmsrest.updateOverlay('3', {"match":{"overlayAcl":"{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"dst_ip\":\"%s\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % (self.overlays[1],srcSubnet2)}, "boostTraffic":boosted})

    def restoreOverlays(self):
        self.gmsrest.updateOverlay('1', {"match": {
            "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" %
                          self.overlays[0]}, "boostTraffic": True})
        self.gmsrest.updateOverlay('3', {"match": {
            "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" %
                          self.overlays[1]}, "boostTraffic": True})

    def addsubnets(self):
        self.step.genStep("Add subnet on spc.")
        self.spc_session.execute("subnet %s/32 nexthop %s" % (self.tb_params['TG5_DPIP'], self.tb_params['VR1-eth1']))

    def restore(self):
        self.restoreOverlays()
        self.deleteCfgSubnets(self.spc_session)
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))
        self.spc_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['SP3_APPIP'], self.zone_ids[6]))

    def test_zbf_interaction_boost_per_overlay(self):
        """
        1. create overlay1 with zone1, with overlay acl matching tgA to tgB and overlay2 with zone2, with overlay acl matching tgA to tgD.Make sure that for both the overlays, respective lan to overlayzones are allowed bidirectionaly for required traffic.
        2. Apply both the overlays ecv_A,ecv_B and ecv_D [DUT's]
        3. Initiate a ssh session from TGA to TGB
        4. Make sure that session is successful without boost and using overlay1 [caputure the flow and make sure that ""TCP Acceleration Info"" is set to ""Boost optimization Disabled""  and ""TCP Acceleration Status"" is set to ""No""]
        5. Initiate a ssh session from TGA to TGD
        6. Make sure that session is successful without boost and using overlay2 [caputure the flow and make sure that ""TCP Acceleration Info"" is set to ""Boost optimization Disabled""  and ""TCP Acceleration Status"" is set to ""No""].Post verrification terminate the sessions
        7. Enable the boost for both the overlays and do synchronize
        8. Repeat the above tests and  make sure that both the flows are using different respective matching overlays and both the flows are bootsted [capture the flows and make sure that "" TCP Acceleration Configured "" is set to ""yes"" and ""TCP Acceleration Configured"" is set to ""Yes"" ]

        :return:
        """
        self.updateOverlays(False)
        self.setInterfaceZone(self.intf_zone)
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))
        self.applyOverlays()
        self.addsubnets()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        time.sleep(15)

        # Boost disabled
        if self.beyond830:
            self.route_priority = '20002'
        else:
            self.route_priority = '20000'
        #### Added
        self.opt_accel_status = 'Yes'
        self.opt_accel_info = None
        self.opt_accel_configured = 'Yes'
        ####
        # self.opt_accel_status = 'No'
        # self.opt_accel_info = 'Boost optimization Disabled'
        # self.opt_accel_configured = 'No'
        self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[1]['datapath_ip']
        self.src_sess = self.tgs[0]['tgsess']
        self.dst_sess = self.tgs[1]['tgsess']
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()
        time.sleep(60)

        if self.beyond830:
            self.route_priority = '20003'
        else:
            self.route_priority = '20001'
        ####Added
        self.spc_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['SP3_APPIP'], self.zone_ids[4]))
        self.opt_accel_status = 'No'
        self.opt_accel_info = 'Boost optimization Disabled'
        self.opt_accel_configured = 'No'
        ####
        self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[2]['datapath_ip']
        self.src_sess = self.tgs[0]['tgsess']
        self.dst_sess = self.tgs[2]['tgsess']
        self.route_rx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.route_tx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[4], self.zone_ids[0], self.zone_ids[4])
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        # Boost enabled
        self.updateOverlays(True)
        time.sleep(60)

        if self.beyond830:
            self.route_priority = '20002'
        else:
            self.route_priority = '20000'
        self.opt_accel_status = 'Yes'
        self.opt_accel_info = None
        self.opt_accel_configured = 'Yes'
        self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[1]['datapath_ip']
        self.src_sess = self.tgs[0]['tgsess']
        self.dst_sess = self.tgs[1]['tgsess']
        #### Added
        # self.route_rx_action = "to_%s_%s-%s" % (self.sps[0]['name'], self.labels[2], self.labels[2])
        # self.route_tx_action = "to_%s_%s-%s" % (self.sps[0]['name'], self.labels[2], self.labels[2])
        ####
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[3], self.zone_ids[0], self.zone_ids[3])
        time.sleep(60)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        if self.beyond830:
            self.route_priority = '20003'
        else:
            self.route_priority = '20001'
        self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip = self.tgs[2]['datapath_ip']
        self.src_sess = self.tgs[0]['tgsess']
        self.dst_sess = self.tgs[2]['tgsess']
        self.route_rx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.route_tx_action = "to_%s_%s" % (self.sps[2]['name'], self.overlays[1])
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[4], self.zone_ids[0], self.zone_ids[4])
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()