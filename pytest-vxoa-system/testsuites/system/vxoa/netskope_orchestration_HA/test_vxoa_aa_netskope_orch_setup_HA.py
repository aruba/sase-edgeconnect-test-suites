import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_netskope_orch_HA,
    pytest.mark.systemtest_netskope_orch_mini_HA,
    pytest.mark.test_vxoa_aa_netskope_orch_setup_HA,
    pytest.mark.netskope_orch_sanity
]
class test_aa_netskope_orch_setup_HA(SystemNetskopeOrchTemp, TestCase):
    """
    Netskope Orchestration with HA Setup
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:
    1. Configure Valid Subscription Credentials
    2. Verify if Connectivity is UP
    3. Save Existing Deployment without HA
    4. Create WAN Labels & Update labels in Deployment
    5. Create HA Group
    6. Write Saved old deployment in old_netskope_deplyment yaml files
    7. Configure Netskope Interface Labels Primary - LTE ,Secondary - INET1 & Backup - INET2
    8. Create Overlay & Add Netskope Cloud in Overlay Breakout
    """

    def test_aa_netskope_orch_setup_HA(self):
        self.step.genStep("######## Create WAN Labels & Update labels in Deployment #######")
        self.create_label(type="lan", name=self.loopback_orch_label, active=True)
        self.step.genInfo("########### Create a Loopback interfaces thru' Orchestrartion ########")
        self.create_loopback_orch()

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        json_data["modeIfs"][3]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][4]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][5]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.step.genInfo(json_data)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        json_data["modeIfs"][3]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][4]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        self.step.genInfo(ret)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.step.genInfo(json_data)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        json_data["modeIfs"][2]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

        self.set_geo_location_for_appliances()
        self.netskope_set_appliance_location(sp=self.sps[0], address=self.app_location[0],
                                             city=self.app_location[1], state=self.app_location[
                2], zipcode=self.app_location[3], country=self.app_location[4])
        self.step.genStep("############ Configure Valid Subscription Credentials #############")
        self.subscribe_netskope(polling_interval=120, check_connectivity=False)
        time.sleep(10)
        self.step.genStep("######## Verify if Connectivity is UP #############")
        assert_true(self.check_connectivity_netskope(expected="up"))

        nepk1 = self.gmsrest.getAppliancesNepk(self.HA_apps[0])
        nepk2 = self.gmsrest.getAppliancesNepk(self.HA_apps[1])

        self.step.genStep("######## Save Existing Deployment without HA ########")
        app1_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk1))
        app2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % str(nepk2))

        self.old_netskope_app1_deployment = copy.deepcopy(app1_deployment)
        self.old_netskope_app2_deployment = copy.deepcopy(app2_deployment)

        self.create_label(type="wan", name='INET1', active=True)
        self.create_label(type="wan", name='INET2', active=True)
        self.create_label(type="wan", name='LTE', active=True)
        self.create_label(type="wan", name="INET3", active=True)
        self.create_label(type="wan", name="INET4", active=True)
        self.create_label(type="lan", name='Voice', active=True)
        self.create_label(type="lan", name='Data', active=True)

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="LTE", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan3", sp=self.sps[0], lable="INET2", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[0], lable="Voice", type="lan")
        self._add_Lan_WAN_label(interface="lan2", sp=self.sps[0], lable="Data", type="lan")

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[1], lable="INET3", type="wan")
        self._add_Lan_WAN_label(interface="wan3", sp=self.sps[1], lable="INET4", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[1], lable="Voice", type="lan")
        self._add_Lan_WAN_label(interface="lan2", sp=self.sps[1], lable="Data", type="lan")

        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="LTE", type="wan")
        self._add_Lan_WAN_label(interface="lan0", sp=self.sps[2], lable="Voice", type="lan")

        self.step.genStep("######## Create HA Group #######" )
        self.createHAgroup(appliance1=self.HA_apps[0], appliance2=self.HA_apps[1], haint1="lan1", haint2="lan1")

        self.step.genStep("######## Write Saved old deployment in old_netskope_deplyment yaml "
                          "files ##########")
        with open("app1_netskope_dep.yaml", 'w+') as fw1:
            json_str_app1 = json.dumps(self.old_netskope_app1_deployment)
            fw1.write(json_str_app1)
            fw1.seek(0)
            content1 = fw1.readlines()
            self.step.genInfo("app1 deployment %s" % content1)

        with open("app2_netskope_dep.yaml", 'w+') as fw1:
            json_str_app1 = json.dumps(self.old_netskope_app2_deployment)
            fw1.write(json_str_app1)
            fw1.seek(0)
            content1 = fw1.readlines()
            self.step.genInfo("app2 deployment %s" % content1)

        self.step.genStep("########## Configure Netskope Interface Labels Primary - LTE , "
                          "Secondary - INET1 & Backup - INET2 ############### ")
        self.configure_netskope(primary_labels=self.netskope_primary_labels,
                                secondary_labels=self.netskope_secondary_labels,
                                backup_labels=self.netskope_backup_labels)

        self.step.genStep("####### Create Overlay & Add Netskope Cloud in Overlay Breakout #######")
        self.create_netskope_bio()
        time.sleep(20)
        self.apply_netskope_bio()






        
