import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_over_100_failed_from_gms
]
class TestVlanOver100FailedFromGMS(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49525: Verify that GMS does not accept configuration of VLAN interfaces beyond 100
    author: ytan
    """
    def test_vlan_over_100_failed_from_gms(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. From the GMS, open the Appliance deployment page of the Appliance, configure 100 VLAN interfaces with valid IP address/mask.')
        self.step.genStep("a. Configure 100 VLAN interfaces on LAN interface in ILRM mode.")
        self.configureSubInterfaceFromGMS(self.c_deployment, interface_name="lan0", num=self.max_vlan, start=131)

        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=self.max_vlan))
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])

        self.step.genStep("2. Configure appliance with VLANs exceeding 100 and apply the configuration. ")
        self.c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        try:
            self.configureSubInterfaceFromGMS(self.c_deployment, interface_name="lan0", num=self.max_vlan+20, start=131)
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            self.step.genInfo(str(e))
            assert_true("Bad Request" in str(e))

    def init(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        self.orig_deploymentjson = copy.deepcopy(self.c_deployment)


    def configureSubInterfaceFromGMS(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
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
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, json_data)
        self.step.genInfo(ret)

    def verifyVLANIPAndId(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                i = 131
                for item in mIf["applianceIPs"][1:]:
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = i
                    i = i + 1
                    assert_true(item["ip"] == vlan_ip)
                    assert_true(item["vlan"] == vlan_id)
                if i == num + 131:
                    return True
        return False

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
