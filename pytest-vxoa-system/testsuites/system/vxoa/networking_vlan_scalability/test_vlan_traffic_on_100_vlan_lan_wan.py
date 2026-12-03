import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_100_vlan_lan_wan
]
class TestVlanTrafficOn100LanWan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49526: Verification of data traffic over 100 VLANs configured on LAN/WAN interfaces
    author: ytan
    """
    def test_vlan_traffic_on_100_vlan_lan_wan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. From the appliance deployment page, configure 100 VLAN interfaces on LAN network')
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=self.max_vlan, start=131)

        time.sleep(15)
        self.step.genStep("2. From tga initiate traffic to 'WAN' of ECVA matching the IP address of the VLAN interfaces.")
        self.verifyTrafficForLan0(131, 130+self.max_vlan)

        self.step.genStep("3. Repeat the tests with 100 VLAN interfaces created on the WAN interface(s).")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[1])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=self.max_vlan, start=131)

        self.step.genStep("4. From tga initiate traffic to the 'WANEM' via the WAN VLAN interfaces. ")
        self.verifyTrafficForWan0(131, 130+self.max_vlan)

        self.step.genStep("5. Repeat the tests with 50 LAN VLAN interfaces and 50 WAN VLAN interfaces.")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[1])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=50, start=131)
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=self.max_vlan-50, start=181)

        self.verifyTrafficForLan0(131, 180)
        self.verifyTrafficForWan0(181, 180+self.max_vlan-50)

    def verifyTrafficForLan0(self, start, end):
        self.test_vlans_lan = [random.randint(start, start+25), random.randint(start+26, end)]
        for vlan in self.test_vlans_lan:
            self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
            self.tgs[0]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))
            self.tgs[0]["tgsess"].execute("ip route add %s/32 via 10.21.%d.10 dev eth1.%d" % (self.tb_para["ecvb-wan0-ip"], vlan, vlan))
            output1 = self.spsessions[1].execute("show interface lan0.%d" % vlan, timeout=200)
            output = self.tgs[0]["tgsess"].execute("ping %s -c 10 -s 1000 -I eth1.%d" % (self.tb_para["ecvb-wan0-ip"], vlan), timeout=30)
            self.step.genInfo(output)
            assert_true("10 received" in output)
            output2 = self.spsessions[1].execute("show interface lan0.%d" % vlan, timeout=200)
            self.checkData(output1, output2)
            self.tgs[0]["tgsess"].execute("ip link delete eth1.%d" % vlan)
            time.sleep(10)

    def verifyTrafficForWan0(self, start, end):
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        mid = (end - start)//2
        self.test_vlans_wan = [random.randint(start, start + mid), random.randint(start + mid + 1, end)]
        for vlan in self.test_vlans_wan:
            self.wanemsession.execute("ip link add link eth2 name eth2.%d type vlan id %d" % (vlan, vlan))
            self.wanemsession.execute(("ifconfig eth2.%d 10.21.%d.1 netmask 255.255.255.0") % (vlan, vlan))
            self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1427') + "/32  via 10.21.%d.10 dev eth2.%d") % (vlan, vlan))
            output1 = self.spsessions[1].execute("show interface wan0.%d" % vlan, timeout=200)
            output = self.tgs[0]["tgsess"].execute("ping 10.21.%d.1 -c 10 -s 1000 -I eth1" % vlan, timeout=30)
            self.step.genInfo(output)
            assert_true("10 received" in output)
            output2 = self.spsessions[1].execute("show interface wan0.%d" % vlan, timeout=200)
            self.checkData(output1, output2)
            self.wanemsession.execute("ip link delete eth2.%d" % vlan)
            time.sleep(10)

    def checkData(self, output1, output2):
        lines = output1.splitlines()
        before = {}
        for line in lines:
            fields = line.split(":")
            if len(fields) > 1:
                before[fields[0].strip()] = fields[1].strip()

        lines = output2.splitlines()
        after = {}
        for line in lines:
            fields = line.split(":")
            if len(fields) > 1:
                after[fields[0].strip()] = fields[1].strip()

        self.step.genInfo("Check data on interface is correct.")
        assert_true(int(after["RX bytes"]) - int(before["RX bytes"]) >= 10000)
        assert_true(int(after["TX bytes"]) - int(before["TX bytes"]) >= 10000)
        assert_true(int(after["RX packets"]) - int(before["RX packets"]) >= 10)
        assert_true(int(after["TX packets"]) - int(before["TX packets"]) >= 10)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.step.genInfo(json.dumps(self.b_deployment))
        self.orig_deploymentjson = copy.deepcopy(self.b_deployment)
        self.wanemsession = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {"outbound": 4000}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        return ret

    def verifyVLANIPAndId(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                i = start
                for item in mIf["applianceIPs"][1:]:
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = i
                    i = i + 1
                    assert_true(item["ip"] == vlan_ip)
                    assert_true(item["vlan"] == vlan_id)
                if i == num + start:
                    return True
        return False

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[1])
        for i in self.test_vlans_lan:
            self.tgs[0]["tgsess"].execute("ip link delete eth1.%d" % i)
        for i in self.test_vlans_wan:
            self.wanemsession.execute("ip link delete eth3.%d" % i)
