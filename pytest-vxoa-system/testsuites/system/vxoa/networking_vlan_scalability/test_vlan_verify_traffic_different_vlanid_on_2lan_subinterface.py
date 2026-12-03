import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_traffic_different_vlanid_on_2lan_subinterface,
    pytest.mark.skip()
]
class TestVlanVerifyTrafficDifferentVlanIdOn2LanSubinterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49508: Verification of traffic when two LAN sub interfaces are configured with different VLAN IDs
    author: ytan
    """
    def test_vlan_verify_traffic_different_vlanid_on_2lan_subinterface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1455'))
        self.step.genStep(('1. Configure VLAN interface on LAN0 with VLAN ID 20 (ip address/mask ' + lab_credentials.get('ip_1362') + '/24)'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        ret = self.configureSubInterfaceVLANId(restData, interface_name="lan0", vlan_id=20)
        assert_true("successfully" in ret)

        self.vlan_ip = (lab_credentials.get('ip_1460'))
        self.step.genStep(('2. Configure VLAN interface on LAN0 with VLAN ID 30 (ip address/mask ' + lab_credentials.get('ip_2054') + '/24)'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        ret = self.configureSubInterfaceVLANId(restData, interface_name="lan0", vlan_id=30)
        assert_true("successfully" in ret)

        self.step.genStep("3. Create routes on tga.20 connected to LAN0 for reaching tga.30 of LAN0 and vice versa.")
        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.20 type vlan id 20")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.20 " + lab_credentials.get('ip_1456') + " netmask 255.255.255.0"))

        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.30 type vlan id 30")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.30 " + lab_credentials.get('ip_1461') + " netmask 255.255.255.0"))
        output = self.tgs[0]["tgsess"].execute("ifconfig")

        self.tgs[0]["tgsess"].execute("echo 0 > /proc/sys/net/ipv4/conf/eth1.20/rp_filter")
        self.tgs[0]["tgsess"].execute("echo 0 > /proc/sys/net/ipv4/conf/eth1.30/rp_filter")
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1461') + "/32 via " + lab_credentials.get('ip_1455') + " dev eth1.20"))
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1456') + "/32 via " + lab_credentials.get('ip_1460') + " dev eth1.30"))
        self.tgs[0]["tgsess"].execute("nohup tcpdump -i eth1 icmp -n -e -w /tmp/vlan.pcap &")
        time.sleep(50)
        output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1461') + " -I eth1.20 -c 20"), timeout=50)
        self.step.genInfo(output)
        assert_true("20 received" in output)
        self.tgs[0]["tgsess"].execute("killall tcpdump")
        self.tgs[0]["tgsess"].execute("")
        output = self.tgs[0]["tgsess"].execute("tcpdump -i eth1 -n -e -r /tmp/vlan.pcap")
        assert_true(output.count("vlan 20") >= 10)
        assert_true(output.count("vlan 30") >= 10)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.orig_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        restData =  copy.deepcopy(self.orig_deploymentjson)

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": "" if vlan_id==0 else str(vlan_id),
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
        return ret

    def configureInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["vlan"]=str(vlan_id)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        return ret

    def modifySubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for ip in mIf["applianceIPs"]:
                    if ip["ip"] == self.vlan_ip:
                        ip["vlan"] = str(vlan_id)
                        break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.spsessions[2].execute("wr m")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.20")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.30")

