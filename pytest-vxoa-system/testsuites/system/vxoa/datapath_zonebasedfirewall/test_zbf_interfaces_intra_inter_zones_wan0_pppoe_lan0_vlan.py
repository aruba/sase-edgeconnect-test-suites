import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_interfaces_intra_inter_zones_wan0_pppoe_lan0_vlan,
    pytest.mark.skip()
]
class TestZbfInterfacesIntraInterZonesWan0PPPOELan0Vlan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44805: Test interfaces intra and inter zones by zoning wan0 pppoe and lan0 vlan together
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
        self.pppoe_names = ['ppp0']
        self.pppoe_auth = self.drive_data['pppoe_auth']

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
        self.route_group = [["%s (P2P)" % self.passthrough, "lan0.%s" % self.vlan_id],
                            ["%s (P2P)" % self.passthrough, "lan1"],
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

        self.step.genStep("Bring up the pppoe server.")
        self.wesessions[0].execute("killall -9 pppd pppoe-server")
        self.wesessions[0].execute("pppoe-server -L %s -p /etc/ppp/allip -I eth2" % self.tb_params['wanem1-eth2'])

        self.step.genStep("Add PPPoE interfaces: %s." % self.pppoe_names)
        self.__delPPPoE()
        self.__createPPPoE(list(range(len(self.pppoe_names))))

        self.spb_session.execute("no system router rtr3")
        self.spb_session.execute("system router rtr3 create interface %s wan" % self.pppoe_names[0])
        self.spb_session.execute('system router rtr3 pppoe 0 inbound-max-bw 200000')
        self.spb_session.execute('system router rtr3 pppoe 0 outbound-max-bw 200000')
        self.spb_session.execute('system router rtr3 pppoe 0 security-mode 0')

        self.step.genStep("Assign zone %s to interface ppp0." % self.zones[0])
        self.__setZoneToPPPoE()

        self.step.genStep("Sleep 15 seconds to let pppoe interfaces acquire IP address from server automatically.")
        time.sleep(15)

        self.step.genStep("Add route on wanem for back way.")
        self.delRoute(self.wesessions[0], self.vlan_dpip)
        self.addRoute(self.wesessions[0], self.vlan_dpip, self.drive_data['ppp0_ip'][0])
        self.delRoute(self.wesessions[0], self.tb_params['TG4-eth1'])
        self.addRoute(self.wesessions[0], self.tb_params['TG4-eth1'], self.drive_data['ppp0_ip'][0])

        self.step.genStep("Add vlan interface lan0.%s." % self.vlan_id)
        self.spb_session.execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan_spip, self.vlan_id))

        self.step.genStep("On tg3, replace default route with nexthop %s." % self.vlan_spip)
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.vlan_spip)

    def __createPPPoE(self, index):
        pppoes = {}
        for i in index:
            pppoe_temp = {"ppp%s" % i:
                              {
                                  "DNS2":"0.0.0.0",
                                  "DNS1":"0.0.0.0",
                                  "DEFAULTROUTE":False,
                                  "PING":0,
                                  "CLAMPMSS":1412,
                                  "DEMAND":False,
                                  "CONNECT_POLL":2,
                                  "UNIT":0,
                                  "ACNAME":"",
                                  "PPPOE_TIMEOUT":80,
                                  "LINUX_PLUGIN":"/etc/ppp/plugins/rp-pppoe.so",
                                  "ETH":"wan%s" % i,
                                  "PASSWORD": self.pppoe_auth[1],
                                  "CONNECT_TIMEOUT":30,
                                  "DNSTYPE":"NOCHANGE",
                                  "RETRY_ON_FAILURE":True,
                                  "FIREWALL":0,
                                  "PPPD_EXTRA":"",
                                  "PEERDNS":False,
                                  "PPPOE_EXTRA":"",
                                  "SERVICENAME":"",
                                  "SYNCHRONOUS":False,
                                  "USERNAME":"%s" % self.pppoe_auth[0],
                                  "self":"ppp%s" % i,
                                  "LCP-INTERVAL":20,
                                  "LCP-FAILURE":3
                              }
                          }
            pppoes.update(pppoe_temp)
        appliancePostByIndex(RestURL.PPPOE_CONFIG, pppoes, 'b')

    def __delPPPoE(self):
        try:
            pppoes = list(applianceGetByIndex(RestURL.PPPOE_CONFIG, 'b').keys())
        except:
            pppoes = []
        list(map(lambda x: applianceRestDeleteByIndex(RestURL.PPPOE_DELETE % x, 'b'), pppoes))

    def __setZoneToPPPoE(self):
        deployment = applianceGetByIndex(RestURL.DEPLOYMENT, 'b')
        for intf in deployment['modeIfs']:
            if intf['devNum'] == 'rtr3':
                intf['applianceIPs'][0]['zone'] = self.zone_ids[0]
                break
        appliancePostByIndex(RestURL.DEPLOYMENT, deployment, 'b')

    def restore(self):
        self.step.genStep("Restore interfaces.")
        self.setInterfaceZone(restore=True)

        self.step.genStep("Delete PPPoE interfaces.")
        self.__delPPPoE()

        self.step.genStep("Restore route on wanem.")
        self.delRoute(self.wesessions[0], self.vlan_dpip)
        self.delRoute(self.wesessions[0], self.tb_params['TG4-eth1'])

        self.step.genStep("Stop pppoe server.")
        list(map(lambda x: x.execute("killall -9 pppd pppoe-server"), self.wesessions))

        self.step.genStep("On tg3, restore default route with nexthop %s." % self.tb_params["evcb-lan0-ip"])
        self.delRoute(self.tgs[0]['tgsess'], 'default')
        self.addRoute(self.tgs[0]['tgsess'], 'default', self.tb_params["evcb-lan0-ip"])

    def additionalSettings(self):
        if self.seq == 2: self.setInterfaceZone({'lan1':'0'})

    def test_zbf_interfaces_intra_inter_zones_wan0_pppoe_lan0_vlan(self):
        self.systemVxoaZoneBasedFirewallInterfacesTemp()