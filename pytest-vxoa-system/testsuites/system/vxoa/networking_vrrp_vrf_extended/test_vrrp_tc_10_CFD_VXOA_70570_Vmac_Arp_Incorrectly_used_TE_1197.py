import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_10_CFD_VXOA_70570_Vmac_Arp_Incorrectly_used_TE_1197
]
class testVrrpTc10CfdVxoa70570VmacArpIncorrectlyUsedTe1197(SystemVxoaVRRPVrfExtendedTemp, SystemVxoaVRFTemp, TestCase):
    """
        TE-1197:    ARP requests on VLAN interfaces are incorrectly using the ‘sender MAC address’ as the physical MAC instead of VMAC [VXOA-70570]
        CFD JIRA:   VXOA-70570 : Devices acting as VRRP master are handling arp incorrectly.
        author:     Pavan

        Topology:
                                                         _______________________
                                                        |Autofeat1_ORCHESTRATOR|
                                                        -----------------------
                                                                  |
                                            --------------Autofeat1-ECVA
                                            |
                    Autofeat1-TGA -----------
                                            |
                                            --------------Autofeat1-ECVB

        Testcase:    ARP requests on VLAN interfaces are incorrectly using the ‘sender MAC address’ as the physical MAC instead of VMAC [VXOA-70570]

        Test steps:
                    1. Enable vmac in appliance:
                        EC(config)# vrrp vmac enable
                    2. Configure subinterfaces on lan0.100 of both appliances ECVA and ECVB
                    3. configure vlan 100 on TGA and add ip address
                    4. Configure VRRP on both appliances ECVA and ECVB for lan0.100 interface
                    5. VErify that appliances get  vrrp vmac on cli
                    6. On Master alone in sps shell verify master has vmac as mac addresse with below command:
                        ip link show lan0.100
                    7. From TGA use Arping tool and verify that ping responds are got from vmac

        Supported VXOA version: NA
        Feature:                vrrp, vmac
        Keyword:                vrrp, vmac
        Category/Group:         test_vrrp_tc_10_CFD_VXOA_70570_Vmac_Arp_Incorrectly_used_TE_1197, networking_vrrp_vrf_extended
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default", "Default", "Default"]
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        # AppA lan0 -Green, AppB lan0 -Green, AppC lan0 -Red ,AppD lan0 -Red
        self.segs = [self.all_segments[0], self.all_segments[0],self.all_segments[1],self.all_segments[1]]
        self.ifaces = self.drive_data['lan_ifaces']
        self.tgs_ip_to_add_dnat_rule = self.drive_data["tgs_ip"]
        #vrrp
        self.priority = self.drive_data['priority']
        self.vrrp_ip = self.drive_data['vrrp_ip']
        self.auth_string = self.drive_data['auth_string']
        self.group = self.drive_data['group']
        self.vrrp_broadcast_ip = self.drive_data['vrrp_broadcast_ip']
        self.vrrp_diff_subnet_ip = self.drive_data['vrrp_diff_subnet_ip']
        self.vmac_bit = self.drive_data['vmac_bit'][0]
        self.vmac_bit_small = self.drive_data['vmac_bit_small'][0]
        self.count = self.drive_data['count'][0]
        self.vrrp_group_sub_int = self.drive_data['vrrp_group_sub_int']
        #tg
        self.vlan_id = self.drive_data['vlan_id']
        self.sub_int_ip = self.drive_data['sub_int_ip']
        self.tgs = createSpecificTgInfos(["tga", "tgc"], params_match_rule='full')
        self.tga = self.tgs[0]
        self.tgc = self.tgs[1]
        #dep json
        dep_json_data_ecva = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.ecva_dep_json= copy.deepcopy(dep_json_data_ecva)
        dep_json_data_ecvb = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ecvb_dep_json= copy.deepcopy(dep_json_data_ecvb)

    def test_vrrp_tc_10_CFD_VXOA_70570_Vmac_Arp_Incorrectly_used_TE_1197(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 10:ARP requests on VLAN interfaces are incorrectly using the ‘sender MAC address’ as the physical MAC instead of VMAC [VXOA-70570]")
        self.step.genInfo("===========================================================================")

        self.configureSubInterfaceOnAppliance(interface_name=self.ifaces[0], sp=self.sps[0],
                                              vlanIdStart=self.vlan_id[0], ip=self.sub_int_ip[0])
        self.configureSubInterfaceOnAppliance(interface_name=self.ifaces[0], sp=self.sps[1],
                                              vlanIdStart=self.vlan_id[0], ip=self.sub_int_ip[1])
        self.config_vlan_on_tg(config=False)
        self.config_vlan_on_tg()
        self.delete_vrrp(self.sps[0])
        self.delete_vrrp(self.sps[1])
        self.config_vmac(self.spsessions[0])
        self.config_vmac(self.spsessions[1])
        self.configure_vrrp_sub_intf(self.vrrp_ip[1], self.ifaces[4], self.priority[0], self.vrrp_group_sub_int[0],
                                     self.sps[0])
        self.configure_vrrp_sub_intf(self.vrrp_ip[1], self.ifaces[4], self.priority[0], self.vrrp_group_sub_int[0],
                                     self.sps[1])
        self.arp_ping_from_tg()
        self.verify_vmac(self.spsessions[0])
        self.verify_vmac(self.spsessions[1])
        self.verify_vmac_on_shell(self.spsessions[0])
        self.verify_vmac_on_shell(self.spsessions[1],expected=False)

        self.step.genInfo(" Change priority on Master so that master becomes backup ")
        self.configure_vrrp_sub_intf(self.vrrp_ip[1], self.ifaces[4], self.priority[1], self.vrrp_group_sub_int[0],
                                     self.sps[0])
        time.sleep(30)

        self.arp_ping_from_tg()
        self.verify_vmac(self.spsessions[0])
        self.verify_vmac(self.spsessions[1])
        self.verify_vmac_on_shell(self.spsessions[0], expected=False)
        self.verify_vmac_on_shell(self.spsessions[1])

    def tearDown(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 10: Tear Down ")
        self.step.genInfo("===========================================================================")
        self.config_vlan_on_tg(config=False)
        self.delete_vrrp(self.sps[0])
        self.delete_vrrp(self.sps[1])
        self.config_vmac(self.spsessions[0],config=False)
        self.config_vmac(self.spsessions[1],config=False)
        self.restore_deployment(self.sps[0],self.ecva_dep_json)
        self.restore_deployment(self.sps[1],self.ecvb_dep_json)
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], self.priority[0], self.auth_string[0], self.group[0],
                            self.sps[1])
