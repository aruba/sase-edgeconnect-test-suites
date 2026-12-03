import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_lan1_vlan_lan0_vlan
]
class TestZbfInterfacesIntraInterZonesLan1VlanLan0Vlan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44770: Test interfaces intra and inter zones by zoning lan1 vlan and lan0 vlan together
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG4', 'TG3']
        self.vlan_id0 = self.drive_data['vlan_id'][0]
        self.vlan_spip0 = re.findall(r'\d+\.\d+\.', self.tb_params["evcb-lan0-ip"])[0] + self.vlan_id0 + re.findall(r'\.\d+$', self.tb_params["evcb-lan0-ip"])[0]
        self.vlan_dpip0 = re.findall(r'\d+\.\d+\.', self.tb_params["TG3_DPIP"])[0] + self.vlan_id0 + re.findall(r'\.\d+$', self.tb_params["TG3_DPIP"])[0]
        self.vlan_id1 = self.drive_data['vlan_id'][1]
        self.vlan_spip1 = re.findall(r'\d+\.\d+\.', self.tb_params["evcb-lan1-ip"])[0] + self.vlan_id1 + re.findall(r'\.\d+$', self.tb_params["evcb-lan1-ip"])[0]
        self.vlan_dpip1 = re.findall(r'\d+\.\d+\.', self.tb_params["TG4_DPIP"])[0] + self.vlan_id1 + re.findall(r'\.\d+$', self.tb_params["TG4_DPIP"])[0]
        self.ports += list(self.drive_data['ports_for_allow_all'])

        self.store = "Store"
        self.breakout = "Breakout"
        self.default = "Default"
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        self.store_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.store})])
        self.breakout_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.breakout})])
        self.intf_zone = {'lan0': str(self.store_zoneid),
                          'lan0.%s' % self.vlan_id0: str(self.store_zoneid),
                          'lan1': str(self.store_zoneid),
                          'lan1.%s' % self.vlan_id1: str(self.store_zoneid),
                          'wan0': str(self.breakout_zoneid)}
        # self.intf_zone = {'lan0': self.zone_ids[0],
        #                   'lan0.%s' % self.vlan_id0: self.zone_ids[0],
        #                   'lan1': self.zone_ids[0],
        #                   'lan1.%s' % self.vlan_id1: self.zone_ids[0],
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
        self.route_group = [["%s (lan0.%s)" % (self.passthroughunshaped, self.vlan_id0), "lan1.%s" % self.vlan_id1],
                            ["%s (wan0)" % self.passthrough, "lan1.%s" % self.vlan_id1],
                            ["%s (wan1)" % self.passthrough, ""]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.tgs[0]['tgsess'], self.tgs[1]['tgsess']],
                              [self.tgs[0]['tgsess'], self.wesessions[0]],
                              [self.tgs[0]['tgsess'], self.wesessions[1]]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.vlan_dpip1, self.vlan_dpip0],
                           [self.vlan_dpip1, self.tb_params['wanem1-eth2']],
                           [self.vlan_dpip1, self.tb_params['wanem2-eth2']]]
        self.step.genStep("Add vlan lan0.%s." % self.vlan_id0)
        self.spb_session.execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan_spip0, self.vlan_id0))
        self.step.genStep("Add vlan lan1.%s." % self.vlan_id1)
        self.spb_session.execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan_spip1, self.vlan_id1))
        self.step.genStep("On tg3, replace default route with nexthop %s." % self.vlan_spip0)
        self.step.genStep("Create Vlan interface on the tg")
        self.tgs[1]['tgsess'].execute(f'sudo ip link add link eth1 name eth1.{self.vlan_id0} type vlan id {self.vlan_id0}')
        self.tgs[1]['tgsess'].execute(f'sudo ip addr add {self.vlan_dpip0}/24 dev eth1.{self.vlan_id0}')
        self.tgs[1]['tgsess'].execute(f'sudo ip link set eth1.{self.vlan_id0} up')
        time.sleep(10)
        self.delRoute(self.tgs[1]['tgsess'], 'default')
        self.addRoute(self.tgs[1]['tgsess'], 'default', self.vlan_spip0)
        self.step.genStep("On tg4, replace default route with nexthop %s." % self.vlan_spip1)
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.vlan_spip1)
        self.step.genStep("On wanem1, add route.")
        self.delRoute(self.wesessions[0], self.vlan_dpip1)
        self.addRoute(self.wesessions[0], self.vlan_dpip1, self.tb_params["SP2_APPIP"])

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)
        self.step.genStep("On tg3, restore default route with nexthop %s." % self.tb_params["evcb-lan0-ip"])
        self.delRoute(self.tgs[1]['tgsess'], 'default')
        self.addRoute(self.tgs[1]['tgsess'], 'default', self.tb_params["evcb-lan0-ip"])
        self.tgs[1]['tgsess'].execute(
            f'sudo ip link del link eth1 name eth1.{self.vlan_id0} type vlan id {self.vlan_id0}')
        self.step.genStep("On tg4, restore default route with nexthop %s." % self.tb_params["evcb-lan1-ip"])
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.tb_params["evcb-lan1-ip"])
        self.step.genStep("On wanem1, delete route.")
        self.delRoute(self.wesessions[0], self.vlan_dpip1)

    def test_zbf_interfaces_intra_inter_zones_lan1_vlan_lan0_vlan(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()