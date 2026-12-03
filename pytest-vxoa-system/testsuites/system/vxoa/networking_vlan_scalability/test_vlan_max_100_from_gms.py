import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_max_100_from_gms
]
class TestVlan100MaxFromGMS(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49500: Creation of 100 VLANS from the Orchestrator and verifying the config after save and reboot
    author: ytan
    """
    def test_vlan_max_100_from_gms(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        half_vlan = self.max_vlan//2
        self.step.genStep('From the GMS navigate to the appliance from "Deployment" page configure any of the following')
        self.step.genStep("a. Configure 100 VLAN interfaces on LAN interface in ILRM mode.")
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="lan0", num=self.max_vlan)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=self.max_vlan))
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])

        self.step.genStep("b. Configure 100 VLAN interfaces on the WAN interface either in ILRM or in Classical router mode.")
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="wan0", num=self.max_vlan)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="wan0", num=self.max_vlan))
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])

        self.step.genStep("c. Configure 100 VLAN interfaces on LAN and WAN interfaces (50 on LAN and 50 on WAN interfaces)")
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="lan0", num=half_vlan)
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="wan0", num=self.max_vlan-half_vlan)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=half_vlan))
        assert_true(self.verifyVLANIPAndId(restData, interface_name="wan0", num=self.max_vlan-half_vlan))

        self.step.genStep("d. Configure 32 VLAN interface in Bridge mode.")
        self.step.genStep("Save the configuration and reboot the appliance.")
        self.reboot_appliance(self.spsessions[0], force=True)
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=half_vlan))
        assert_true(self.verifyVLANIPAndId(restData, interface_name="wan0", num=self.max_vlan-half_vlan))
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])

        self.step.genStep("Repeat the tests with different number of combination of LAN and Wan interfaces configured with VLANs")
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="lan0", num=30)
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="wan0", num=self.max_vlan-30)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=30))
        assert_true(self.verifyVLANIPAndId(restData, interface_name="wan0", num=self.max_vlan-30))

    def init(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.orig_deploymentjson = copy.deepcopy(self.a_deployment)


    def configureSubInterfaceFromGMS(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                if interface_name.startswith("lan"):
                    start = 2
                else:
                    start = 131
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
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
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, json_data)
        self.step.genInfo(ret)

    def verifyVLANIPAndId(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                if interface_name.startswith("lan"):
                    i = 2
                else:
                    i = 131

                j = 0
                for item in mIf["applianceIPs"][1:]:
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = i
                    j = j + 1
                    i = i + 1
                    assert_true(item["ip"] == vlan_ip)
                    assert_true(item["vlan"] == vlan_id)
                if j == num:
                    return True
        return False

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])
