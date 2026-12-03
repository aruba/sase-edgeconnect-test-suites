import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_vlan_tag_contents_on_lan_interface,
    pytest.mark.skip()
]
class TestVlanTagContentsOnLanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49502: Validating the VLAN tag contents on LAN interface
    author: ytan
    """
    def test_vlan_verify_vlan_tag_contents_on_lan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1455'))
        self.step.genStep('Create a sub interface on the LAN0 with VlanID 20')
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="lan0", vlan_id=21)

        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.21 type vlan id 21")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.21 " + lab_credentials.get('ip_1456') + " netmask 255.255.255.0"))
        output = self.tgs[0]["tgsess"].execute("ifconfig")
        self.step.genInfo(output)

        self.step.genStep(("2. Ping from the tga to ECVA lan0.21 ip (" + lab_credentials.get('ip_1382') + ") and capture the packets on eth1.21 of tga and on lan0.21 of ECVA"))
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1.21 icmp -n -e -c 5 -w /tmp/vlan.pcap &")
        # self.spsession_shell.execute("nohup tcpdump -i lan0.21 icmp -n -e -c 5 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1455') + " -I eth1.21 -c 10"), timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1.21 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_false("vlan 21" in output)
        # output = self.spsession_shell.execute("tcpdump -i lan0.21 -n -e -r /tmp/vlan.pcap")
        # assert_false("vlan 21" in output)


        self.step.genStep("3. Repeat the test step 2 and capture the packets on eth1 of tga and on lan0 of ECVA.")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 icmp -n -e -c 10 -w /tmp/vlan.pcap &")
        # self.spsession_shell.execute("nohup tcpdump -i lan0 icmp -n -e -c 5 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1455') + " -I eth1.21 -c 20"), timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_true(output.count("vlan 21") >= 5)
        assert_true(output.count("IPv4") >= 5)
        assert_true(output.count("p 0") >= 5)
        # assert_true("vlan 21" in output)
        # assert_true("IPv4" in output)
        # assert_true("p 0" in output)
        # # output = self.spsession_shell.execute("tcpdump -i lan0 -n -e -r /tmp/vlan.pcap")
        # assert_true("vlan 21" in output)
        # assert_true("IPv4" in output)
        # assert_true("p 0" in output)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.orig_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.spsession_shell = ApplianceSession(self.sps[2])
        # applianceCliToShell(self.spsession_shell)

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": "",
          "wanSide": False,
          "lanSide": True,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {}
        }
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(subInterface_data)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.spsessions[2].execute("wr m")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.21")

