import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_wan0_allow_all_lan0
]
class TestZbfInterfacesIntraInterZonesWan0AllowAllLan0(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44794: Test interfaces intra and inter zones by zoning wan0 Allow All and lan0 together
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.ports += list(self.drive_data['ports_store_to_corporate'])

        self.store = "Store"
        self.corporate = "Corporate"
        self.default = "Default"
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        self.store_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.store})])
        self.corporate_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.corporate})])
        self.intf_zone = {'lan0': str(self.store_zoneid),
                          'lan1': str(self.corporate_zoneid),
                          'wan0': str(self.store_zoneid)}
        # self.intf_zone = {'lan0': self.zone_ids[0],
        #                   'lan1': self.zone_ids[2],
        #                   'wan0': self.zone_ids[0]}
        self.wan_fw = {'wan0': 0}
        self.wesessions.append(createWanemCliSession(0))
        # security - priority, map, action, reason, ingress zone, egress zone
        # self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
        #                        ['10',"%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2]),"Allow", "Policy", None, None],
        #                        [None, None, "Deny", "Implicit Policy", self.zones[0], self.zones[6]]]
        self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
                               ['10',"%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.store_zoneid, self.corporate_zoneid),"Allow", "Policy", None, None],
                               [None, None, "Deny", "Implicit Policy", self.zones[0], self.default]]
        # route - wan routing, lan routing
        self.route_group = [["%s (wan0)" % self.passthrough, "lan0"],
                            ["%s (wan0)" % self.passthrough, "lan1"],
                            ["None", "lan1"]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.wesessions[0], self.tgs[0]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.tb_params['wanem1-eth2'], self.tgs[0]['datapath_ip']],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']]]

        self.step.genStep("On wanem1, add route.")
        self.delRoute(self.wesessions[0], self.tb_params['TG4_DPIP'])
        self.addRoute(self.wesessions[0], self.tb_params['TG4_DPIP'], self.tb_params["SP2_APPIP"])

    def additionalSettings(self):
        if self.seq == 2: self.setInterfaceZone({'lan1':'0'})

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)

        self.step.genStep("On wanem1, delete route.")
        self.delRoute(self.wesessions[0], self.tb_params['TG4_DPIP'])

    def test_zbf_interfaces_intra_inter_zones_wan0_allow_all_lan0(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()