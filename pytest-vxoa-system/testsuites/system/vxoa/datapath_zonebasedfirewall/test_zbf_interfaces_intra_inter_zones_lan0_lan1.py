import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_lan0_lan1
]
class TestZbfInterfacesIntraInterZonesLan0Lan1(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44768: Test interfaces intra and inter zones by zoning lan0 and lan1 together
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.store = "Store"
        self.breakout = "Breakout"
        self.default = "Default"
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        self.store_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.store})])
        self.breakout_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.breakout})])

        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.intf_zone = {'lan0': str(self.store_zoneid),
                          'lan1': str(self.store_zoneid),
                          'wan0': str(self.breakout_zoneid)}
        # self.intf_zone = {'lan0': self.zone_ids[0],
        #                   'lan1': self.zone_ids[0],
        #                   'wan0': self.zone_ids[5]}
        self.wesessions.append(createWanemCliSession(0))
        self.wesessions.append(createWanemCliSession(1))
        # security - priority, map, action, reason, ingress zone, egress zone
        # self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
        #                        ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[5], self.zone_ids[0], self.zone_ids[5]), "Allow", "Policy", None, None],
        #                        [None, None, "Deny", "Implicit Policy", self.zones[0], self.zones[6]]]
        self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
                               ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[5], self.store_zoneid, self.breakout_zoneid), "Allow", "Policy", None, None],
                               [None, None, "Deny", "Implicit Policy", self.zones[0], self.default]]
        # route - wan routing, lan routing
        self.route_group = [["%s (lan1)" % self.passthroughunshaped, "lan0"],
                            ["%s (wan0)" % self.passthrough, "lan0"],
                            ["%s (wan1)" % self.passthrough, ""]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.tgs[0]['tgsess'], self.tgs[1]['tgsess']],
                              [self.tgs[0]['tgsess'], self.wesessions[0]],
                              [self.tgs[0]['tgsess'], self.wesessions[1]]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']],
                           [self.tgs[0]['datapath_ip'], self.tb_params['wanem1-eth2']],
                           [self.tgs[0]['datapath_ip'], self.tb_params['wanem2-eth2']]]

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)

    def test_zbf_interfaces_intra_inter_zones_lan0_lan1(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()