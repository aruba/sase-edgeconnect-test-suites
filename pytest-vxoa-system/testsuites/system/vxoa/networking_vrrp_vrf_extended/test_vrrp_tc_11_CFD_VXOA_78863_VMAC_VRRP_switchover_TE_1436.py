import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import re

pytestmark = [
    pytest.mark.networking_vrrp_vrf_extended,
    pytest.mark.test_vrrp_tc_11_CFD_VXOA_78863_VMAC_VRRP_switchover_TE_1436
]
class testVrrpTc11CfdVxoa78863VMACVRRPSwitchoverTe1436(SystemVxoaVRRPVrfExtendedTemp, SystemVxoaVRFTemp, TestCase):
    """
        TE-1436:    Unable to ping to peer IP on VRRP switchover when VMAC is enabled
        CFD JIRA:   [VXOA-78863] Not able to PING management IP address randomly after upgrading from <redacted-ip> to <redacted-ip>
        author:     Daneswari

        Topology:
                                                         _______________________
                                                        |Autofeat1_ORCHESTRATOR|
                                                        -----------------------
                                                                  |
                                            --------------Autofeat1-ECVA
                                            |
                                           VRRP
                                            |
                                            --------------Autofeat1-ECVB

        Testcase:  [VXOA-78863] Not able to PING management IP address randomly after upgrading from <redacted-ip> to <redacted-ip>

        Test steps:
                    1. Enable vmac in appliance:
                        EC(config)# vrrp vmac enable
                    2.Configure VRRP on both ecva and ecvb with different priority such as 128 and 130 respectively,
                    in way such that ecvb is master and ecva is backup device.
                    3. Verify the ARP entries in both appliances - “show neighbor”. VIP and ecvb’s lan0 IP are mapped
                    to VMAC seen in ecva ARP entry, then ecva’s lan0 IP mapped to Physical MAC of ecva are seen in ecvb ARP entry.
                    4. Change the priority of ecva, configure higher than ecvb’s for example 135. Wait until ecva becomes master.
                    5. Verify the ARP entries are not flushed out and re-learnt in ecva.
                    6. Remove VRRP instance and verify that in ecva the VMAC is not replaced by physical MAC of ecvb lan0
                    7. Verify that ping to peer ip from ecva.

        Supported VXOA version: 9.x
        Feature:                vrrp, vmac
        Keyword:                vrrp, vmac
        Category/Group:         test_vrrp_tc_11_CFD_VXOA_78863_VMAC_VRRP_switchover_TE_1436, networking_vrrp_vrf_extended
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
        self.ecva_lan0_ip = self.drive_data['ecva_lan0'][0]
        self.ecvb_lan0_ip = self.drive_data['ecvb_lan0'][0]
        self.ecva_lan0_mac = self.drive_data['ecva_lan0_mac'][0]
        self.ecvb_lan0_mac = self.drive_data['ecvb_lan0_mac'][0]
        #self.tgs = createSpecificTgInfos(["tga", "tgc"], params_match_rule='full')
        #self.tga = self.tgs[0]
        #self.tgc = self.tgs[1]
        #dep json

    def test_vrrp_tc_11_CFD_VXOA_78863_VMAC_VRRP_switchover_TE_1436(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 11: ARP requests on VLAN interfaces are incorrectly using the ‘sender MAC address’ as the physical MAC instead of VMAC [VXOA-70570]")
        self.step.genInfo("===========================================================================")

        self.delete_vrrp(self.sps[0])
        self.delete_vrrp(self.sps[1])
        self.step.genStep("Configure VMAC on both appliances")
        self.config_vmac(self.spsessions[0])
        self.config_vmac(self.spsessions[1])

        self.step.genStep("Configure VRRP on both appliances")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], 128, self.auth_string[0], self.group[0],
                            self.sps[0])
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0],130, self.auth_string[0], self.group[0],
                            self.sps[1])
        time.sleep(30)

        self.step.genStep("Verify the VMAC and VRRP in both appliances Master and Backup states")
        #self.verify_vmac(self.spsessions[0])
        #self.verify_vmac(self.spsessions[1])
        self.verify_vrrp_appliance(self.spsessions[0], "128", self.group[0], "backup")
        self.verify_vrrp_appliance(self.spsessions[1], "130", self.group[0], "master")

        self.step.genStep("Verify the ARP entries in both appliances with cmd: show neighbor")
        self.verify_arp_entries(self.spsessions[0], self.ecvb_lan0_ip, self.vmac_bit_small, "lan0")
        self.verify_arp_entries(self.spsessions[1], self.ecva_lan0_ip, self.ecva_lan0_mac.lower(), "lan0")

        self.step.genStep("Verify the initial flows")
        self.verify_flows()

        self.step.genStep("Change the priority of ecva, configure higher than ecvb’s for example 135")
        self.configure_vrrp(self.vrrp_ip[0], self.ifaces[0], 135, self.auth_string[0], self.group[0],
                            self.sps[0])

        self.step.genStep("Wait until ecva becomes master")
        time.sleep(30)
        self.verify_vrrp_appliance(self.spsessions[0], "135", self.group[0], "master")
        self.verify_vrrp_appliance(self.spsessions[1], "130", self.group[0], "backup")

        self.step.genStep("Verify the ARP entries are flushed out and re-learnt in ecva")
        self.verify_arp_entries(self.spsessions[0], self.ecvb_lan0_ip, self.ecvb_lan0_mac.lower(), "lan0")
        self.verify_arp_entries(self.spsessions[1], self.ecva_lan0_ip, self.vmac_bit_small.lower(), "lan0")

        self.step.genStep("Verify the flows after changing the priority")
        self.verify_flows()

        self.step.genStep("Remove VRRP instance and verify that in ecva, VMAC is replaced by physical MAC of ecvb lan0")
        self.delete_vrrp(self.sps[0])
        self.delete_vrrp(self.sps[1])
        self.verify_arp_entries(self.spsessions[0], self.ecvb_lan0_ip, self.ecvb_lan0_mac.lower(), "lan0")
        self.step.genStep("Verify the flows after removing the vrrp instance")
        self.verify_flows()

    def verify_flows(self):
        self.step.genStep("Verify that ping to peer ip from ecva")
        self.sendallTraffic(src=self.sps[0], dst=self.sps[1], src_ip=self.ecva_lan0_ip, ping=False, ping_sp=True,
                            src_type='sp', dst_type='sp', dst_ip=self.ecvb_lan0_ip, ping_int="lan0 -c 20")

        time.sleep(5)
        seg_id = self.get_segment_id(segment=self.all_segments[0])
        seg = self.all_segments[0] + " (" + str(seg_id) + ")"
        expected_flow_details_sp = [  # ecva
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': "icmp"  # icmp
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.ecva_lan0_ip, dst_ip=self.ecvb_lan0_ip, sp=self.sps[0], port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp))
        assert_false(self.verifyFlowDetail(src_ip=self.ecvb_lan0_ip, dst_ip=self.ecva_lan0_ip, sp=self.sps[1],
                                           port=0, section='General', sub_section='Stats',
                                           flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.ecvb_lan0_ip, dst_ip=self.ecva_lan0_ip, sp=self.sps[1],
                                           port=0, section='General', sub_section='Stats',
                                           flow_field="Inbound Ratio", value=''))

    def verify_vmac(self,sp):
        self.step.genInfo("verify if vmac is configured on appliance")
        result = sp.execute("show vrrp ")
        time.sleep(10)
        assert_true(self.vmac_bit_small in result)

    def tearDown(self):

        self.step.genInfo("===========================================================================")
        self.step.genStep("TC 11: Tear Down ")
        self.step.genInfo("===========================================================================")
        self.config_vmac(self.spsessions[0], config=False)
        self.config_vmac(self.spsessions[1], config=False)
        self.delete_vrrp(self.sps[0])
        self.delete_vrrp(self.sps[1])

