import pytest
import time
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_scale_temp import SystemVxoaNATScaleTemp
from templates.vxoa.system_vxoa_ospf_vrf_temp import SystemVxoaOspfVrf
from api.cli.vspherecli import VsphereCli


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_scale_automation,
    pytest.mark.system_test_vxoa_NAT_scale_automation_512_cases,
    pytest.mark.test_00_NAT_scale_auto_setup
]
class Test00NATScaleSetup(SystemVxoaOspfVrf,SystemVxoaNATScaleTemp):
    """
    NAT Scale Automation setup
    Description:create 24 subinterface and nat rules on them and create traffic from spirent and verify NAT.
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Remove the default Overlay Association then delete overlay.
        2. Create 24 subinterface on ecva1 and ecvb
        3. create BIO and apply it.
        4. Modify labels on appliances.

    """
    def setUp(self):
        self.base_init()
        self.base_vrfs = self.drive_data['dep_vrfs']
        self.base_zones = self.drive_data['dep_zones']
        self.sub_intf_ip_start_a1=self.drive_data['sub_intf_ip_start_a1'][0]
        self.sub_intf_ip_start_b = self.drive_data['sub_intf_ip_start_b'][0]
        self.vsphere_ip_addr = self.tb_params['VSPHERE-IPADRR']
        self.vsphere_username = self.tb_params['VSPHERE-USERNAME']
        self.vsphere_passwd = self.tb_params['VSPHERE-PASSWORD']
        for sp in self.sps:
            if "a1" in sp['name']:
                self.appliance_a1 = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("a1")
                self.app_sess_a1 = ApplianceSession(sp)
            if "a2" in sp['name']:
                self.appliance_a2 = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("a2")
                self.app_sess_a2 = ApplianceSession(sp)
            if "b" in sp['name']:
                self.appliance_b = sp
                self.app_sess = ApMgmGlobals.getApplianceByIndex("b")
                self.app_sess_b = ApplianceSession(sp)
        self.nepk_a1 = self.gmsrest.getAppliancesNepk(self.appliance_a1['name'])
        self.nepk_b = self.gmsrest.getAppliancesNepk(self.appliance_b['name'])
        self.lanInterfaceName = "lan0"
        self.vlanIdStart = 100
        self.no_of_sub_interfacs_to_config = 24
        self.BIOdetail = {'name': "Catchall",
                          'wanPorts': {"primary": ["1"], "backup": []},
                          'boostTraffic': True,
                          'zoneId': 0,
                          'overlayFallbackOption': '1',
                          'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"primary": [], "backup": []}},
                          'match': {
                              "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

    def test_00_NAT_Scale_setup(self):
        self.step.genStep("Power off and power on the Spirents")
        vsphere_cli = VsphereCli(self.vsphere_ip_addr, self.vsphere_username, self.vsphere_passwd)
        vsphere_cli.create_session()
        for vm in self.drive_data['spirent_names']:
            vsphere_cli.power_off_vm(vm)
        time.sleep(15)
        for vm in self.drive_data['spirent_names']:
            vsphere_cli.power_on_vm(vm)
        vsphere_cli.close_session()

        # self.delete_segments()
        self.disable_vrf()
        self.update_deployment_profile(
            sp=self.appliance_a1, all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.update_deployment_profile(
            sp=self.appliance_a2, all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=['NoLabel', 'NoLabel'])
        self.update_deployment_profile(
            sp=self.appliance_b, all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.removeBIO()
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                                sp=self.appliance_a1,num=self.no_of_sub_interfacs_to_config,
                                                vlanIdStart=self.vlanIdStart,ip_nw_starts_from=self.sub_intf_ip_start_a1)
        self.configureSubInterfaceOnAppliance(interface_name=self.lanInterfaceName,
                                              sp=self.appliance_b, num=self.no_of_sub_interfacs_to_config, vlanIdStart=self.vlanIdStart,
                                              ip_nw_starts_from=self.sub_intf_ip_start_b)
        self.createBIO()
        self.applyBIO()
        
    def tearDown(self):
        pass
