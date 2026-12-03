import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_on_wan_interface
]
class TestVlanOnWanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49499: Validation of VLAN configuration on the WAN interface of appliance
    author: ytan
    """
    def test_vlan_on_wan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1443'))
        self.step.genStep('From CLI of the appliance execute the command "show interfaces wan0"')
        output = self.spsessions[0].execute("show interfaces wan0")
        assert_true("%s" % self.tb_para["ecva-wan0-ip"] in output)

        self.step.genStep('From the appliance Deployment page, configure WAN0 with VlanID 10')
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson = copy.deepcopy(restData)
        self.configureVLANId(restData)

        self.step.genStep('Verify the dynamically created interface from the appliance UI')
        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.verifyVLANId(output, interface_name="wan0", vlan_id=10)

        self.step.genStep('Save the configurations and reboot the appliance')
        self.reboot_appliance(self.spsessions[0], force=True)
        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.verifyVLANId(output, interface_name="wan0", vlan_id=10)

        self.spsessions[0] = ApplianceSession(self.sps[0])
        output = self.spsessions[0].execute("show interfaces wan0.10")
        assert_true("%s" % self.tb_para["ecva-wan0-ip"] in output)

        self.step.genStep('Create a sub interface on the WAN0 with VlanID 20')
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_id=20)
        output = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        output = self.spsessions[0].execute("show interfaces wan0.20")
        assert_true("%s" % self.vlan_ip in output)

    def configureSubInterfaceVLANId(self, json_data, interface_name="wan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": "",
          "wanSide": True,
          "lanSide": False,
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
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

    def configureVLANId(self, json_data, interface_name="wan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["vlan"] = str(vlan_id)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

    def verifyVLANId(self, json_data, interface_name="wan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                if mIf["applianceIPs"][0]["vlan"] == str(vlan_id):
                    return True
        return False

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])
        self.spsessions[0].execute("wr m")

# {"sysConfig": {"mode": "router", "bonding": false, "tenG": false, "maxBW": "4000", "maxInBWEnabled": false,
#                "maxInBW": "", "useMgmt0": false, "propagateLinkDown": false, "singleBridge": false, "inline": true,
#                "license": {"ecMini": false, "ecPlus": false, "ecBoost": false, "ecBoostBW": 0}, "haIf": ""},
#  "modeIfs": [{"devNum": "rtr_lan0", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
#      {"ip": "<redacted-ip>", "mask": "24", "vlan": "10", "subif": null, "wanNexthop": "", "wanSide": false,
#       "lanSide": true, "dhcp": false, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {}}]},
#              {"devNum": "rtr_lan1", "ifName": "lan1", "ifSide": "lan", "applianceIPs": [
#                  {"ip": "<redacted-ip>", "mask": "24", "subif": null, "wanNexthop": "", "wanSide": false, "lanSide": true,
#                   "dhcp": false, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {}}]},
#              {"devNum": "rtr_wan0", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
#                  {"ip": "<redacted-ip>", "mask": "24", "subif": null, "wanNexthop": "<redacted-ip>", "wanSide": true,
#                   "lanSide": false, "dhcp": false, "harden": 0, "behindNAT": "none", "label": "",
#                   "maxBW": {"outbound": "2000"}}]}, {"devNum": "rtr_wan1", "ifName": "wan1", "ifSide": "wan",
#                                                      "applianceIPs": [{"ip": "<redacted-ip>", "mask": "24", "subif": null,
#                                                                        "wanNexthop": "<redacted-ip>", "wanSide": true,
#                                                                        "lanSide": false, "dhcp": false, "harden": 0,
#                                                                        "behindNAT": "none", "label": "",
#                                                                        "maxBW": {"outbound": "2000"}}]}],
#  "dpRoutes": [],
#  "reboot": {"reboot_type": "Normal", "save_db": true, "clear_nm": false, "next_partition": false, "empty_db": false,
#             "empty_db_err": false, "delay": 0}}
