import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interaction_lan_side_zones
]
class TestZbfInteractionLanSideZones(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-43633: Check ZFW interaction with lan side zones

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']

    def sendTraffic(self):
        self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
        self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        self.step.genStep("Sleep 10 seconds.")
        time.sleep(10)

    def test_zbf_interaction_lan_side_zones(self):
        """
        1. Have the topology one appliance with 2 lan interfaces [lan0 and lan1]
        2. lan0 is connected to tg1 and lan2 is connected to tg2
        3. Create 2 zones, LAN1 and LAN2
        4. Have lan0 interface in LAN1 and lan1 interface in LAN2 zone
        5. without allowing the traffic between LAN1 and LAN2 zones, ping from tg1 to tg2
        6. Make sure ping is dropped on appliance with security deny policy
        7. Allow the bidirectional traffic between LAN1 and LAN2 zones
        8. Ping from tg1 to tg2
        9. Make sure that ping is successful with security policy allowing betwen LAN1 and LAN2

        :return:
        """
        # Store <-> Wireless, Deny All
        self.route_priority = 'default'
        self.route_tx_action = self.passthrough
        self.route_rx_action = 'None'
        self.route_wan_routing = self.passthrough + ' (lan1)'
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = self.zones[0]
        self.security_egress_zone = self.zones[1]
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[1]}
        self.setInterfaceZone(self.intf_zone)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        # Store <-> Breakout, Allow All
        self.route_priority = 'default'
        self.route_tx_action = self.passthroughunshaped
        self.route_rx_action = self.passthroughunshaped
        self.route_wan_routing = self.passthroughunshaped + ' (lan1)'
        self.route_lan_routing = 'lan0'
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[5], self.zone_ids[0], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.security_ingress_zone = None
        self.security_egress_zone = None
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[5]}
        self.setInterfaceZone(self.intf_zone)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()