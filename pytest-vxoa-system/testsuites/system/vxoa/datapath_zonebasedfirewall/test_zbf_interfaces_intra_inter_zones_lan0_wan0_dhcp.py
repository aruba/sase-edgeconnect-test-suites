import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_lan0_wan0_dhcp
]
class TestZbfInterfacesIntraInterZonesLan0Wan0DHCP(DhcpHelpers, SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44645: Test interfaces intra and inter zones by zoning lan0 and wan0 dhcp together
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
                          'lan1': str(self.corporate_zoneid)}
        # self.intf_zone = {'lan0': self.zone_ids[0],
        #                   'lan1': self.zone_ids[2]}
        self.wesessions.append(createWanemCliSession(0))
        self.wesessions.append(createWanemCliSession(1))
        # security - priority, map, action, reason, ingress zone, egress zone
        # self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
        #                        ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2]), "Allow", "Policy", None, None],
        #                        [None, None, "Deny", "Implicit Policy", self.zones[0], self.zones[6]]]

        self.security_group = [[None, None, 'Allow', 'Implicit Policy', self.zones[0], self.zones[0]],
                               ['10', "%s to %s (%s_%s)" % (self.zones[0], self.zones[2], self.store_zoneid, self.corporate_zoneid), "Allow", "Policy", None, None],
                               [None, None, "Deny", "Implicit Policy", self.zones[0], self.default]]

        # route - wan routing, lan routing
        self.route_group = [["%s (wan0)" % self.passthrough, "lan0"],
                            ["%s (lan1)" % self.passthroughunshaped, "lan0"],
                            ["%s (wan1)" % self.passthrough, ""]]

    def createInterfaces(self):
        # src tg session, dst tg session
        self.session_group = [[self.tgs[0]['tgsess'], self.wesessions[0]],
                              [self.tgs[0]['tgsess'], self.tgs[1]['tgsess']],
                              [self.tgs[0]['tgsess'], self.wesessions[1]]]
        # src tg dpip, dst tg dpip
        self.dpip_group = [[self.tgs[0]['datapath_ip'], self.tb_params['wanem1-eth2']],
                           [self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']],
                           [self.tgs[0]['datapath_ip'], self.tb_params['wanem2-eth2']]]

        self.step.genStep("Bring up the dhcp server.")
        self.wesessions[0].execute("service dhcpd restart")
        self.wesessions[1].execute("service dhcpd restart")

        self.step.genStep("Add DHCP interfaces.")
        self.enableDHCP(self.spb_session, self.sps[1], 'wan0')
        self.enableDHCP(self.spb_session, self.sps[1], 'wan1')

        self.step.genStep("Assign zone %s to dhcp interface wan0." % self.zones[0])
        self.__setZoneToDHCP()

        self.step.genStep("Sleep 5 seconds to let pppoe interfaces acquire IP address from server automatically.")
        time.sleep(5)

        self.step.genStep("Add route on wanem for back way.")
        self.delRoute(self.wesessions[0], self.tb_params['TG3-eth1'])
        self.addRoute(self.wesessions[0], self.tb_params['TG3-eth1'], self.drive_data['dhcp_wan0_ip'][0])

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
        self.delRoute(self.wesessions[0], self.tb_params['TG3-eth1'])
        self.addRoute(self.wesessions[0], self.tb_params['TG3-eth1'], self.tb_params['SP2_APPIP'])
        self.step.genStep("Stop dhcp server.")
        self.wesessions[0].execute("service dhcpd stop")
        self.wesessions[1].execute("service dhcpd stop")

    def test_zbf_interfaces_intra_inter_zones_lan0_wan0_dhcp(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()