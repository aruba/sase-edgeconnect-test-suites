import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_interoper_100_vlan_lan_dhcp_relay
]
class TestVlanInteroper100VlanLanDhcpRelay(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49544: Verify the VLAN interoperability with appliance configured as DHCP Relay
    author: ytan
    """
    def test_vlan_interoper_100_vlan_lan_dhcp_relay(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure 100 VLAN interfaces on ECVA with ip and mask on LAN0.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan2", num=self.max_vlan, start=2, appliance_name="spa")

        self.step.genStep("2. Enable DHCP Relay on all the interfaces with DHCP server address as the WANEM-eth1 interface IP.")
        self.removeRoutesOnWanEM()
        self.configWanEm(self.wanemsession, start=2, num=self.max_vlan)
        self.configVlanTG(self.tgs[0]["tgsess"], num=self.max_vlan, start=2, interface_name="eth3")
        self.configDHCPServerWanEm(self.wanemsession, start=2, num=self.max_vlan)

        self.step.genStep("3. Send DHCP requests from the tga interfaces to the ECVA for IP address assignment.")
        interface_str="dhclient "
        for i in range(2, 2+self.max_vlan):
            interface_str = interface_str + "eth3.%d " % i
        self.tgs[0]["tgsess"].execute("killall dhclient")
        output1 = self.tgs[0]["tgsess"].execute("%s -v" % interface_str )
        self.step.genInfo(output1)
        total_ip = 0
        no_ips = []
        for j in range(40):
            output = self.tgs[0]["tgsess"].execute('ip r show| grep "eth3."|grep " src "|cut -d " " -f 3,12')
            total_ip=0
            no_ips = []
            for i in range(2,2+self.max_vlan):
                if "eth3.%d" % i in output:
                    total_ip = total_ip + 1
                else:
                    no_ips.append("eth3.%d" % i)
            if total_ip == self.max_vlan:
                self.step.genInfo("Try loops %s, %d vlan interfaces got ips from dhcp server" % (j, total_ip))
                self.step.genInfo(output)
                break
            else:
                self.step.genInfo("Try loops %s, there is only %d interfaces got dhcp ip" % (j, total_ip))
                if j < 20:
                    time.sleep(20)
                # else:
                #     self.tgs[0]["tgsess"].execute("killall dhclient")
                #     self.tgs[0]["tgsess"].execute("dhclient %s -v" % ' '.join(no_ips))

        assert_true(total_ip == self.max_vlan, "There is only %d interfaces got dhcp ip" % total_ip)

    def init(self):
        self.tg_names = ["autovls-tga"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.wanemsession = createWanemCliSession()
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth4")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = ""
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if appliance_name.startswith("spa") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {"outbound": "4000"},
                        "dhcpd": {
                            "type": "relay",
                            "server": {
                                "prefix": ("0.0.0.0/0"),
                                "ipStart": ("0.0.0.0"),
                                "ipEnd": ("0.0.0.0"),
                                "gw": [],
                                "dns": [],
                                "ntpd": [],
                                "netbios": [],
                                "netbiosNodeType": "B",
                                "maxLease": 0,
                                "defaultLease": 0,
                                "options": {},
                                "host": {}
                            },
                            "relay": {
                                "dhcpserver": [
                                    (lab_credentials.get('ip_1402'))
                                ],
                                "option82": False,
                                "option82_policy": "append"
                            }
                        }
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2] if appliance_name.startswith("spc") else self.sps[0])
        return ret

    def removeRoutesOnWanEM(self):
        output = self.wanemsession.execute("ip route")
        for i in range(2,102):
            if "10.21.%d.0" % i in output:
                self.wanemsession.execute(("ip route del 10.21.%d.0/24 via " + lab_credentials.get('ip_1403') + " dev eth1") % i)


    def configDHCPServerWanEm(self, session, start=2, num=100):
        template = '''ddns-update-style interim;
ignore client-updates;
subnet <redacted-ip> netmask 255.255.255.0 {
}
'''
        session.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % template)
        for vlan_id in range(start, start + num):
            item='''subnet 10.21.%d.0 netmask 255.255.255.0 {
range 10.21.%d.20 10.21.%d.30;
option subnet-mask 255.255.255.0;
default-lease-time 300;
max-lease-time 300;
}
''' % (vlan_id, vlan_id, vlan_id)
            session.execute("echo '%s' >> /etc/dhcp/dhcpd.conf" % item)
        session.execute("service dhcpd stop")
        session.execute("service dhcpd start")
        session.execute("service dhcpd status")

    def configWanEm(self, session, start=2, num=100):
        for vlan_id in range(start, start+num):
            session.execute(("ip route add 10.21.%d.0/24 via " + lab_credentials.get('ip_1403') + " dev eth1") % vlan_id)

    def configVlanTG(self, session, num=50, start=131, interface_name="eth1"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.wanemsession.execute("service dhcpd stop")
        self.removeRoutesOnWanEM()
        self.tgs[0]["tgsess"].execute("killall dhclient")


