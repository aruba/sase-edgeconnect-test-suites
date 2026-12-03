import lab_credentials
import pytest
import time

from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_traffic_vlan_on_lan_novlan_on_wan
]
class TestVlanVerifyTrafficVlanOnLanNoLanOnWan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49504: Verification of data transfer between VLAN tagged LAN interface and un-tagged WAN interface
    author: ytan
    """
    def test_vlan_verify_traffic_vlan_on_lan_novlan_on_wan(self):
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
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/vlan.pcap")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1.21 -n -e vlan -c 5 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1455') + " -I eth1.21 -c 10"), timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1.21 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_false("vlan 21" in output)

        self.step.genStep("3. Repeat the test step 2 and capture the packets on eth1 of tga and on lan0 of ECVA.")
        #self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 icmp -n -e -c 10 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/vlan.pcap")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 -n -e vlan -c 10 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1455') + " -I eth1.21 -c 10"), timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_true(output.count("vlan 21") >= 5)
        assert_true(output.count("IPv4") >= 5)
        assert_true(output.count("p 0") >= 5)

        self.step.genStep(("4. Ping from tga to WAN0 ip (" + lab_credentials.get('ip_1361') + ") with source as eth1.21 interface (ip route for " + lab_credentials.get('ip_1360') + " should be installed on tga with next hop/gw as " + lab_credentials.get('ip_1382') + ") and capture the packets on WAN0 of ECVA"))
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1457') + "/24 via " + lab_credentials.get('ip_1455') + " dev eth1.21"))
        time.sleep(5)
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/vlan.pcap")
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1.21 -n -e vlan -c 5 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute("ping %s -I eth1.21 -c 10" % self.tb_para["ecvc-wan0-ip"], timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1.21 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_false("vlan 21" in output)

        self.step.genStep(("5. Ping from tga to wan0.31 ip (" + lab_credentials.get('ip_2096') + ") with source as eth1.21 interface (ip route for " + lab_credentials.get('ip_2094') + " should be installed on tga with nexthop/gw as " + lab_credentials.get('ip_1382') + ") and capture the packets on WAN0.31 of ECVA"))
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/vlan.pcap")
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1457') + "/24 via " + lab_credentials.get('ip_1455') + " dev eth1.21"))
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1.21 -n -e vlan -c 5 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1459') + " -I eth1.21 -c 10"), timeout=40)
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1.21 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_false("vlan 21" in output)

        self.step.genStep(("6. Ping from tga to wanem ip (" + lab_credentials.get('ip_2095') + ") with source as eth1.21 interface (ip route for " + lab_credentials.get('ip_2094') + " should be installed on tga with nexthop/gw as " + lab_credentials.get('ip_1382') + " and corresponding route on wanem) and capture the packets on eth1 interface of wanem"))
        self.wanemsession.execute("rm -rf /tmp/vlan.pcap")
        self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1454') + "/24 via " + lab_credentials.get('ip_1434') + " dev eth3"))
        time.sleep(30)
        self.wanemsession.execute("nohup tcpdump -i eth3 -n -e vlan -c 10 -w /tmp/vlan.pcap &")
        self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1458') + " -I eth1.21 -c 10"), timeout=40)
        output = self.wanemsession.execute("tcpdump -i eth3 -n -e -r /tmp/vlan.pcap")
        self.step.genInfo(output)
        assert_true(output.count("vlan 31") >= 5)
        assert_true(output.count("IPv4") >= 5)
        assert_true(output.count("p 0") >= 5)


    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.orig_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        restData =  copy.deepcopy(self.orig_deploymentjson)
        self.vlan_ip = (lab_credentials.get('ip_1459'))
        self.wanNexthop = (lab_credentials.get('ip_1458'))
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_id=31)
        self.wanemsession = createWanemCliSession()
        self.wanemsession.execute("ip link add link eth3 name eth3.31 type vlan id 31")
        self.wanemsession.execute(("ifconfig eth3.31 " + lab_credentials.get('ip_1458') + " netmask 255.255.255.0"))
        self.tgs[0]["tgsess"].execute("pkill ping")
        self.tgs[0]["tgsess"].execute("pkill tcpdump")
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/*")
        self.tgs[0]["tgsess"].execute("rm -rf *.out")
        self.tgs[0]["tgsess"].execute("rm -rf *.log")

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": self.wanNexthop if interface_name.startswith("wan") else "",
          "wanSide": False if interface_name.startswith("lan") else True,
          "lanSide": False if interface_name.startswith("wan") else True,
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
        self.wanemsession.execute("ip link delete eth3.31")
        self.tgs[0]["tgsess"].execute("rm -rf /tmp/vlan.pcap")
        self.wanemsession.execute("rm -rf /tmp/vlan.pcap")

