import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_compatibility_dhcp_server_lan
]
class TestVlanCompatibilityDhcpServerLan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49537: Verify the VLAN compatibility with DHCP server configured on LAN interfaces
    author: ytan
    """
    def test_vlan_compatibility_dhcp_server_lan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure 100 VLAN interfaces on ECVA with ip and mask.')
        self.step.genStep("2. Enable DHCP Server on all the interfaces with IP-range, default gateway, DNS, etc.")
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="lan0", num=self.max_vlan)

        self.step.genStep("3. Send DHCP requests from the tga interfaces to the ECVA for IP address assignment.")
        self.configDHCPClientOnTg()
        time.sleep(100)
        self.verifyIPAddrOfClient()

    def verifyIPAddrOfClient(self):
        for vlan in range(130 + self.max_vlan, 130, -1):
            ip = ""
            for i in range(100):
                ip = self.tgs[0]["tgsess"].execute("ifconfig eth1.%d | grep 'inet.*broadcast' | grep -v 0.0.0.0 | awk '{print $2}'" % vlan)
                if len(ip) > 7:
                    self.step.genInfo("Vlan %d got ip address: %s." % (vlan, ip))
                    break
                else:
                    self.step.genInfo("Didn't get ip address on vlan %d, try %d times" % (vlan, i))
                    time.sleep(5)
            assert_true(len(ip) > 7, "There is no ip address got on vlan %d" % vlan)

    def configDHCPClientOnTg(self):
        self.tgs[0]["tgsess"].execute("killall dhclient")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth1")
        interface_all = ""
        for vlan in range(131, 131+self.max_vlan):
            self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
            interface_all = interface_all + "eth1.%d " % vlan

        output = self.tgs[0]["tgsess"].execute("dhclient %s" % interface_all, timeout=200)
        self.step.genInfo(output)

        output = self.tgs[0]["tgsess"].execute("ifconfig", timeout=10)
        self.step.genInfo(output)


    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.orig_deploymentjson_c = copy.deepcopy(self.c_deployment)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(131, 131 + num):
                    vlan_ip = "10.21.%d.12" % i
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {},
                        "dhcpd": {
                            "type": "server",
                            "server": {
                                "prefix": "10.21.%d.0/24" % i,
                                "ipStart": "10.21.%d.30" % i,
                                "ipEnd": "10.21.%d.100" % i,
                                "gw": [
                                    "10.21.%d.12" % i
                                ],
                                "dns": [],
                                "ntpd": [],
                                "netbios": [],
                                "netbiosNodeType": "B",
                                "maxLease": "10800",
                                "defaultLease": "10800",
                                "options": {},
                                "host": {},
                                "mask": "",
                                "startOffset": "",
                                "endOffset": "",
                                "defGwEnable": False
                            },
                            "relay": {
                                "dhcpserver": [],
                                "option82": False,
                                "option82_policy": "append"
                            }
                        }
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)


    def tearDown_Case(self):
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth1")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
