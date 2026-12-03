import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_wan0_dhcp_lan0_vlan
]
class TestZbfInterfacesIntraInterZonesWan0DHCPLan0Vlan(DhcpHelpers, SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44819: Test interfaces intra and inter zones by zoning wan0 dhcp and lan0 vlan together
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.vlan_id = self.drive_data['vlan_id'][0]
        self.vlan_spip = re.findall(r'\d+\.\d+\.', self.tb_params["evcb-lan0-ip"])[0] + self.vlan_id + \
                         re.findall(r'\.\d+$', self.tb_params["evcb-lan0-ip"])[0]
        self.vlan_dpip = re.findall(r'\d+\.\d+\.', self.tb_params["TG3_DPIP"])[0] + self.vlan_id + \
                         re.findall(r'\.\d+$', self.tb_params["TG3_DPIP"])[0]
        self.ports += list(self.drive_data['ports_store_to_corporate'])

        self.store = "Store"
        self.corporate = "Corporate"
        self.default = "Default"
        zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        self.store_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.store})])
        self.corporate_zoneid = int(list(zones_rest.keys())[list(zones_rest.values()).index({'name': self.corporate})])
        self.intf_zone = {'lan0': str(self.store_zoneid),
                          'lan0.%s' % self.vlan_id: str(self.store_zoneid),
                          'lan1': str(self.corporate_zoneid)}
        # self.intf_zone = {'lan0': self.zone_ids[0],
        #                   'lan0.%s' % self.vlan_id: self.zone_ids[0],
        #                   'lan1': self.zone_ids[2]}
        self.wesessions.append(createWanemCliSession(0))
        # security - priority, map, action, reason, ingress zone, egress zone
        # self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
        #                        ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2]), "Allow", "Policy", None, None],
        #                        [None, None, "Deny", "Implicit Policy", self.zones[0], self.zones[6]]]
        self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
                               ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.store_zoneid, self.corporate_zoneid), "Allow", "Policy", None, None],
                               [None, None, "Deny", "Implicit Policy", self.zones[0], self.default]]
        # route - wan routing, lan routing
        self.route_group = [["%s (wan0)" % self.passthrough, "lan0.%s" % self.vlan_id],
                            ["%s (wan0)" % self.passthrough, "lan1"],
                            ["None", "lan1"]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.wesessions[0], self.tgs[0]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']],
                              [self.wesessions[0], self.tgs[1]['tgsess']]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.tb_params['wanem1-eth2'], self.vlan_dpip],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']],
                           [self.tb_params['wanem1-eth2'], self.tgs[1]['datapath_ip']]]

        self.step.genStep("Bring up the dhcp server.")
        self.wesessions[0].execute("service dhcpd restart")

        self.step.genStep("Add DHCP interfaces.")
        self.enableDHCP(self.spb_session, self.sps[1], 'wan0')

        self.step.genStep("Assign zone %s to dhcp interface wan0." % self.zones[0])
        self.__setZoneToDHCP()

        self.step.genStep("Sleep 5 seconds to let pppoe interfaces acquire IP address from server automatically.")
        time.sleep(5)

        self.step.genStep("Add route on wanem for back way.")
        self.delRoute(self.wesessions[0], self.vlan_dpip)
        self.addRoute(self.wesessions[0], self.vlan_dpip, self.drive_data['dhcp_wan0_ip'][0])
        self.delRoute(self.wesessions[0], self.tb_params['TG4-eth1'])
        self.addRoute(self.wesessions[0], self.tb_params['TG4-eth1'], self.drive_data['dhcp_wan0_ip'][0])

        self.step.genStep("Add vlan interface lan0.%s." % self.vlan_id)
        self.spb_session.execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan_spip, self.vlan_id))

        self.step.genStep("On tg, replace default route with nexthop %s." % self.vlan_spip)
        self.step.genStep("Create Vlan interface on the tg")
        self.tgs[0]['tgsess'].execute(f'sudo ip link add link eth1 name eth1.{self.vlan_id} type vlan id'
                                      f' {self.vlan_id}')
        self.tgs[0]['tgsess'].execute(f'sudo ip addr add {self.vlan_dpip}/24 dev eth1.{self.vlan_id}')
        self.tgs[0]['tgsess'].execute(f'sudo ip link set eth1.{self.vlan_id} up')
        time.sleep(10)
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.vlan_spip)

    def __setZoneToDHCP(self):
        deployment = applianceGetByIndex(RestURL.DEPLOYMENT, 'b')
        for intf in deployment['modeIfs']:
            if intf['devNum'] == 'rtr3':
                intf['applianceIPs'][0]['zone'] = self.zone_ids[0]
                break
        appliancePostByIndex(RestURL.DEPLOYMENT, deployment, 'b')

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)

        self.step.genStep("Restore route on wanem.")
        self.delRoute(self.wesessions[0], self.vlan_dpip)
        self.delRoute(self.wesessions[0], self.tb_params['TG4-eth1'])

        self.step.genStep("Stop dhcp server.")
        self.wesessions[0].execute("service dhcpd stop")

        self.step.genStep("On tg, restore default route with nexthop %s." % self.tb_params["evcb-lan0-ip"])
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.tb_params["evcb-lan0-ip"])
        self.tgs[0]['tgsess'].execute(
            f'sudo ip link del link eth1 name eth1.{self.vlan_id} type vlan id {self.vlan_id}')

    def additionalSettings(self):
        if self.seq == 2: self.setInterfaceZone({'lan1':'0'})

    def test_zbf_interfaces_intra_inter_zones_wan0_dhcp_lan0_vlan(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()