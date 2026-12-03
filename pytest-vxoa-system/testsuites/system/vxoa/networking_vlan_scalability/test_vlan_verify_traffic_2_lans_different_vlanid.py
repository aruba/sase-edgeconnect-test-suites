import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_traffic_2_lans_different_vlanid
]
class TestVlanVerifyTraffic2LansDifferentVlanID(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49507: Verification of traffic when two LAN interfaces are configured with different VLAN ID
    author: ytan
    """
    def test_vlan_verify_traffic_2_lans_different_vlanid(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1455'))
        self.step.genStep(('1. Configure VLAN interface on LAN0 with VLAN ID 20 (ip address/mask ' + lab_credentials.get('ip_1362') + '/24)'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="lan0", vlan_id=21)

        self.vlan_ip = (lab_credentials.get('ip_1462'))
        self.step.genStep(('2. Configure VLAN interface on LAN1 with VLAN ID 30 (ip address/mask ' + lab_credentials.get('ip_2054') + '/24)'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="lan1", vlan_id=31)

        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.21 type vlan id 21")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.21 " + lab_credentials.get('ip_1456') + " netmask 255.255.255.0"))

        self.tgs[0]["tgsess"].execute("ip link add link eth2 name eth2.31 type vlan id 31")
        self.tgs[0]["tgsess"].execute(("ifconfig eth2.31 " + lab_credentials.get('ip_1463') + " netmask 255.255.255.0"))
        output = self.tgs[0]["tgsess"].execute("ifconfig")
        self.step.genInfo(output)

        self.step.genStep("3. Create routes on tga connected to LAN0 for reaching tg of LAN1 and vice versa.")
        output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1455') + " -I eth1.21 -c 10"), timeout=40)
        self.step.genInfo(output)
        assert_true("10 received" in output)

        output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1462') + " -I eth2.31 -c 10"), timeout=40)
        self.step.genInfo(output)
        assert_true("10 received" in output)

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
        self.tgs[0]["tgsess"].execute("ip link delete eth2.31")

