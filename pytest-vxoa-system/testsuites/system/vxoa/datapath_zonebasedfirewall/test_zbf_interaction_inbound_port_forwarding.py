import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interaction_inbound_port_forwarding
]
class TestZbfInteractionInboundPortForwarding(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43625: Check ZFW interaction with port forwarding

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1','TG3']
        self.src_sess = createWanemCliSession(0)
        self.src_ip = self.tb_params['wanem1-eth2']
        self.sp_id = [x for x in getGmsRestSession(GmsRestURL.APPLIANCE) if x['hostName'] == self.sps[1]['name']][0]['id']
        self.flow_sleep = 30

    def sendTraffic(self):
        self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        self.step.genStep("Sleep %s seconds." % self.flow_sleep)
        time.sleep(self.flow_sleep)

    def setInboundPortForwardingRule(self):
        self.step.genStep("Create inbound port forwarding rule: from source of eth2 of wan emulator and destined to its wan0 ip and port 0 TO tgA IP and port 0")
        srcSubnet = '.'.join(self.tb_params["SP2_APPIP"].split('.')[0:3])+".0/24"
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.sp_id, [{"srcSubnet":srcSubnet,"destSubnet":"0.0.0.0/0","destPort":"","protocol":"","targetIp":"","targetPort":"","comment":""}])
        self.step.genInfo('Sleep 3 seconds.')
        time.sleep(3)

    def removeInboundPortForwardingRule(self):
        self.step.genStep("Remove inbound port forwarding rule.")
        postGmsRestSession(GmsRestURL.GMS_PORTFORWARDING2 % self.sp_id, [])

    def test_zbf_interaction_inbound_port_forwarding(self):
        """
        0. ecvA lan interace is LAN zone, wan0 interface is in WAN_UL zone and allow biderectional traffic between LAN and WAN_UL zones
        1. Initaite SSH session from wan emulator to tgA
        2. Make  sure that SSH session is not successful and terminate the session
        3. Configure Inbound Port Forwarding rule on ecv_A, Tranlate packets
        from source of eth1 of wan emulator and destined to its wan0 ip and port 22 TO tgA IP and port 22 [Basically allowing ssh session from wan emulator to tgA with translation]
        4. Initiate SSH session from wan emulator to tgA again
        5. Verify that session shold be successful and terminate the session
        6.Now, deny the traffic from WAN_UL zone to LAN and verify that session is not successful due to security policy denied between egress to ingress zones

        :return:
        """
        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[5]}  # Zone Store, Breakout, Allow All
        self.setInterfaceZone(self.intf_zone)
        self.setWanFirewall({'wan0': '2'})
        self.sendTraffic()
        assert_true(self.verifyFlowsCount('b', 0, ports=['0']))
        self.abortTraffic()

        self.route_priority = '65535'

        if self.beyond830:
            self.passthrough = 'Passthrough_INET1_wan0'

        self.route_tx_action = self.passthrough
        self.route_rx_action = self.passthrough
        self.route_wan_routing = self.passthrough + " (wan0)"
        self.route_lan_routing = 'lan0'
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[0], self.zone_ids[5], self.zone_ids[0])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.nat_type = 'fw-passthru'
        self.nat_direction = 'inbound'
        self.nat_ip = self.dst_ip
        self.setInboundPortForwardingRule()
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[1]}  # Zone Store, Wireless, Deny All
        self.setInterfaceZone(self.intf_zone)
        if self.beyond830:
            self.passthrough = 'Passthrough_INET1_wan0'
        self.route_priority = None
        self.route_tx_action = None
        self.route_rx_action = self.passthrough
        self.route_wan_routing = 'None'
        self.route_lan_routing = 'lan0'
        self.security_priority = None
        self.security_map = None
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = self.zones[1]
        self.security_egress_zone = self.zones[0]
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

    def restore(self):
        self.setWanFirewall({'wan0': '0'})
        self.removeInboundPortForwardingRule()
