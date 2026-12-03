import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_vlan_tag_contents_on_wan_interface,
    pytest.mark.skip()
]
class TestVlanOnWanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49503: Validating of the VLAN tag contents on WAN interface
    author: ytan
    """
    def test_vlan_verify_vlan_tag_contents_on_wan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1460'))
        self.step.genStep(('1. Create a sub interface on WAN0 with VLAN 21 and ip address/mask as ' + lab_credentials.get('ip_1380') + '/24 and create a sub interface with vlan 21 on "wanem" with ip address/mask as ' + lab_credentials.get('ip_1379') + '/24.'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_id=21)

        self.wanemsession.execute("ip link add link eth3 name eth3.21 type vlan id 21")
        self.wanemsession.execute(("ifconfig eth3.21 " + lab_credentials.get('ip_1458') + " netmask 255.255.255.0"))
        output = self.wanemsession.execute("ifconfig")
        self.step.genInfo(output)

        self.step.genStep(("2. Ping from the wanem to ECVA wan0.21 ip (" + lab_credentials.get('ip_1380') + ") and capture the packets on eth1.21 of wanem and on wan0.21 of ECVA"))
        self.wanemsession.execute(("nohup tcpdump -i eth3.21 -n -e -c 5 -w /tmp/vlan.pcap host " + lab_credentials.get('ip_1458') + " &"))
        # self.spsession_shell.execute("nohup tcpdump -i lan0.21 icmp -n -e -c 5 -w /tmp/vlan.pcap &")
        self.wanemsession.execute("ping %s -I eth3.21 -c 10" % self.vlan_ip, timeout=40)
        output = self.wanemsession.execute("tcpdump -i eth3.21 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_false("vlan 21" in output)
        # output = self.spsession_shell.execute("tcpdump -i lan0.21 -n -e -r /tmp/vlan.pcap")
        # assert_false("vlan 21" in output)

        self.step.genStep("3. Repeat the test step 2 and capture the packets on eth1 of wanem and on Wan0 of ECVA.")
        self.wanemsession.execute(("nohup tcpdump -i eth3 -n -e -c 5 -w /tmp/vlan.pcap host " + lab_credentials.get('ip_1458') + " &"))
        # self.spsession_shell.execute("nohup tcpdump -i lan0 icmp -n -e -c 5 -w /tmp/vlan.pcap &")
        self.wanemsession.execute("ping %s -I eth3.21 -c 10" % self.vlan_ip, timeout=40)
        output = self.wanemsession.execute("tcpdump -i eth3 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_true(output.count("vlan 21") == 5)
        assert_true(output.count("IPv4") == 5)
        assert_true(output.count("p 0") == 5)

    def init(self):
        self.wanemsession = createWanemCliSession()
        self.orig_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": (lab_credentials.get('ip_1458')),
          "wanSide": False if interface_name.startswith("lan") else True,
          "lanSide": False if interface_name.startswith("wan") else True,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {"outbound":4000}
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
        self.wanemsession.execute("ip link delete eth3.21")

