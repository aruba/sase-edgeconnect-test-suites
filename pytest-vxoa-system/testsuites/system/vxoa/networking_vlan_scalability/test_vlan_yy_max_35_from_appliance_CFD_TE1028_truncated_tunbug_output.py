import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.networking_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.test_vlan_yy_max_35_from_appliance_CFD_TE1028_truncated_tunbug_output
]
class TestVlan35FromApplianceCFDTE1028(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    CFD automation: TE-1028 (VXOA-60321)
    Truncated tunbug output.
    Creation of 35 VLANs on the appliance and verifying tunbug command.
    author: Daneswari
    """
    def test_vlan_yy_max_35_from_appliance_CFD_TE1028_truncated_tunbug_output(self):
        self.systemVxoaVLANScalabilityTemp()
    def init(self):
        self.no_of_vlans = 35
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.spsessions[0].execute("no system router rtr3")
        self.spsessions[0].execute("no system router rtr4")
        self.reboot_appliance(self.spsessions[0], force=True)
        time.sleep(30)
        self.spsessions[0] = ApplianceSession(self.sps[0])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson = copy.deepcopy(self.a_deployment)

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep("create vlan on ECVA: " + str(self.no_of_vlans))
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan0", num=self.no_of_vlans)
        time.sleep(20)
        self.step.genStep("Verify vlans are created or not")
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        assert_true(self.verifyVLANIPAndId(restData, interface_name="lan0", num=self.no_of_vlans))
        self.step.genStep("Verify tunbug nl1 result")
        tunbug_res_35_ifaces = self.spsessions[0].execute("tunbug nl1")
        self.step.genInfo("size of tunbug nl1 res is : " + str(len(tunbug_res_35_ifaces)))
        self.step.genStep("Verifying tunbug nl1  result size (should be more than 10000 for " +str(self.no_of_vlans)+" vlans)")
        assert_true(len(tunbug_res_35_ifaces) >= 10000, "tunbug nl1 output truncated, it has come less than 10000")
        self.step.genStep("Verif vlan interfaces listed on tunbug nl1 output are exactly "+ str(self.no_of_vlans))
        vlan_created = re.findall("type vlan-router", tunbug_res_35_ifaces)
        assert_equal(len(vlan_created), self.no_of_vlans, "tunbug nl1 result should display properly added "+str(self.no_of_vlans)+" interfaces")

        # verifying it with type vlan-router due to tunbug nl res includes lan0 and wan0 results so it is comming more than expected
        #[root@skumar-tgc ~]# cat test_34 | grep interfaces
        #L3MGR interfaces:34 redundancy:0x3(lan-native-vlan)
        #[root@skumar-tgc ~]# cat test_34 | grep ifindex | wc -l
        #26
        #fixed build
        #[root@skumar-tgc ~]# cat test_fix | grep interfaces
        #L3 interfaces count: 34 max: 127 redundancy: lan-native-vlan (3)
        #[root@skumar-tgc ~]# cat test_fix | grep ifindex | wc -l
        #34

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                if interface_name.startswith("lan"):
                    start = 2
                else:
                    start = 131
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_next_ip = "10.21.%d.1" % i
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next_ip if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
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
        self.step.genStep("remove created vlans on ECVA: " + str(self.no_of_vlans) + " by pushing initial deployment data")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[0])
        time.sleep(20)