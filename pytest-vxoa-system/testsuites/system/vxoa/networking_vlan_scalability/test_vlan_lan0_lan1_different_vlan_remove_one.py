import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_lan0_lan1_different_vlan_remove_one
]
class TestVlanMultiVlanLan0Lan1DiffentVlanRemoveOne(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49913: Automation Task for VXOA-39622 All LAN connectivity lost when one subinterface VLAN tag removed
    author: ytan
    """
    def test_vlan_lan0_lan1_different_vlan_remove_one(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        oper_index = 4
        param_index = 5
        self.step.genStep('1. Create sub-interface on LAN with VLAN ID -100 and VLAN ID-200')
        logs = applianceGetBySp("logViewer/Audit/now/10000", self.sps[0])
        # self.step.genInfo(logs)
        modify_300 = 0
        modify_200 = 0
        modify_100 = 0
        delete_100 = 0
        if logs:
            for item in logs["logEntries"]:
                if "params:rtr1" in item[param_index] and "delete" in item[oper_index]:
                    delete_100 = delete_100 + 1
                if "params:vlan=300" in item[param_index] and "modify" in item[oper_index]:
                    modify_300 = modify_300 + 1
                if "params:vlan=200" in item[param_index] and "modify" in item[oper_index]:
                    modify_200 = modify_200 + 1
                if "params:vlan=100" in item[param_index] and "modify" in item[oper_index]:
                    modify_100 = modify_100 + 1
        else:
            modify_300 += 1
            modify_200 += 1
            modify_100 += 1
            delete_100 += 1

        self.configureInterfaceVLANFromAppliance(self.a_deployment, interface_names=["lan0", "lan2"],
                                                 vlan_tags=["100", "200"], num=2)
        modify_300_1 = 0
        modify_200_1 = 0
        modify_100_1 = 0
        delete_100_1 = 0
        for i in range(10):
            logs = applianceGetBySp("logViewer/Audit/now/10000", self.sps[0])
            # self.step.genInfo(logs)
            modify_300_1 = 0
            modify_200_1 = 0
            modify_100_1 = 0
            delete_100_1 = 0
            for item in logs["logEntries"]:
                if "params:vlan=300" in item[param_index] and "modify" in item[oper_index]:
                    modify_300_1 = modify_300_1 + 1
                if "params:vlan=200" in item[param_index] and "modify" in item[oper_index]:
                    modify_200_1 = modify_200_1 + 1
                if "params:vlan=100" in item[param_index] and "modify" in item[oper_index]:
                    modify_100_1 = modify_100_1 + 1
                if "params:rtr1" in item[param_index] and "delete" in item[oper_index]:
                    delete_100_1 = delete_100_1 + 1
            if modify_100_1 == modify_100 + 1 and modify_200_1 == modify_200 + 1:
                break
            else:
                time.sleep(10)

        assert_true(modify_100_1 == modify_100 + 1)
        assert_true(modify_200_1 == modify_200 + 1)

        self.step.genStep('2. Modify VLAN ID-200 to 300')
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureInterfaceVLANFromAppliance(self.a_deployment, interface_names=["lan0", "lan2"],
                                                 vlan_tags=["100", "300"], num=2)

        self.step.genStep('3. check  Logs in Log viewer and It should not impact sub-interface 100')
        modify_300_2 = 0
        modify_100_2 = 0
        delete_300_2 = 0
        for i in range(10):
            logs = applianceGetBySp("logViewer/Audit/now/10000", self.sps[0])
            # self.step.genInfo(logs)
            modify_300_2 = 0
            modify_100_2 = 0
            delete_300_2 = 0
            for item in logs["logEntries"]:
                if "params:vlan=300" in item[param_index] and "modify" in item[oper_index]:
                    modify_300_2 = modify_300_2 + 1
                if "params:vlan=100" in item[param_index] and "modify" in item[oper_index]:
                    modify_100_2 = modify_100_2 + 1
                if "params:rtr4" in item[param_index] and "delete" in item[oper_index]:
                    delete_300_2 = delete_300_2 + 1

            if modify_100_2 == modify_100_1 and modify_300_2 == modify_300_1 + 1:
                break
            else:
                time.sleep(10)

        assert_true(modify_100_2 == modify_100_1)
        assert_true(modify_300_2 == modify_300_1 + 1)

        self.step.genStep('4. Delete sub-interface with VLAN-ID 300')
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.removeVLANFromAppliance(self.a_deployment, interface_names=["lan2"],
                                                 vlan_tags=["300"], num=1)

        self.step.genStep('5. Check logs and It should delete VLAN-300 sub-intreface')
        for i in range(10):
            logs = applianceGetBySp("logViewer/Audit/now/10000", self.sps[0])
            # self.step.genInfo(logs)

            delete_300_3 = 0
            modify_100_3 = 0
            delete_100_3 = 0
            for item in logs["logEntries"]:
                if "params:rtr1" in item[param_index] and "delete" in item[oper_index]:
                    delete_100_3 = delete_100_3 + 1
                if "params:rtr4" in item[param_index] and "delete" in item[oper_index]:
                    delete_300_3 = delete_300_3 + 1
                if "params:vlan=100" in item[param_index] and "modify" in item[oper_index]:
                    modify_100_3 = modify_100_3 + 1
            if delete_300_3 == delete_300_2 + 1 and delete_100_3 == delete_100_1:
                break
            else:
                time.sleep(10)

        self.step.genStep('6. It should not impact/remove subinterface with VLAN-100')
        assert_true(delete_300_3 == delete_300_2 + 1)
        assert_true(delete_100_3 == delete_100_1)


    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))

    def configureInterfaceVLANFromAppliance(self, json_data, interface_names=[], vlan_tags=[], num=0):
        for mIf in json_data['modeIfs']:
            for i in range(num):
                if mIf['ifName'] == interface_names[i]:
                    mIf["applianceIPs"][0]["vlan"] = vlan_tags[i]
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

    def verifyVLANFromAppliance(self, json_data, interface_names=[], vlan_tags=[], num=0):
        for mIf in json_data['modeIfs']:
            for i in range(num):
                if mIf['ifName'] == interface_names[i]:
                    mIf["applianceIPs"][0]["vlan"] = vlan_tags[i]
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

    def removeVLANFromAppliance(self, json_data, interface_names=[], vlan_tags=[], num=0):
        remove_mIf = []
        for mIf in json_data['modeIfs']:
            for i in range(num):
                if mIf['ifName'] == interface_names[i]:
                    if mIf["applianceIPs"][0]["vlan"] == int(vlan_tags[i]):
                        remove_mIf.append(mIf)

        for mIf in remove_mIf:
            json_data['modeIfs'].remove(mIf)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)


    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])


