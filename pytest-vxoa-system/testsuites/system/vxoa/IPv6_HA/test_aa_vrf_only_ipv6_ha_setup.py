import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.single_stack_ipv6_edge_HA,
    pytest.mark.single_stack_ipv6_edge_HA_mini,
    pytest.mark.test_aa_vrf_only_ipv6_ha_setup
]
class TestVrfOnlyIpv6HaSetup(SystemVxoaIPv6HaSegmentationTemp, TestCase):
    """
    SPATMN-7864: Setup configurations for only ipv6 segment edge HA.
    author: mchavda
    Category/group: vxoa_vrf_single_stack_ipv6_edge_HA
    Feature: Single stack IPv6 Edge HA
    Supported version: 9.6.0 & above
    Test steps:
        1.Configure VRF and enable subnetsharing on appliance with only IPv6 interfaces in HA setup.
        2.Create new v6 labels.
        3. Configure single stack IPv6 on all ECVA, ECVB, ECVC and ECVD appliances.
    """
    def init(self):

        self.ecva_intfs = [self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[0],
                           self.dep_interfaces[1]]
        self.ecvb_intfs = [self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[0]]
        self.ecvc_intfs = [self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[0],
                           self.dep_interfaces[1], self.dep_interfaces[2]]
        self.ecvd_intfs = [self.dep_interfaces[3], self.dep_interfaces[0]]

        self.ecva_labels = [self.all_lan_labels[0], self.all_lan_labels[1], self.all_wan_labels[5],
                            self.all_wan_labels[6]]
        self.ecvb_labels = [self.all_lan_labels[0], self.all_lan_labels[1], self.all_wan_labels[7]]
        self.ecvc_labels = [self.all_lan_labels[0], self.all_lan_labels[1], self.all_wan_labels[5],
                            self.all_wan_labels[6], self.all_wan_labels[7]]
        self.ecvd_labels = [self.all_lan_labels[0], self.all_wan_labels[5]]

        self.ecva_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[4], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.ecvb_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[4], self.dep_fwmodes[0]]
        self.ecvc_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[4], self.dep_fwmodes[0], self.dep_fwmodes[1],
                             self.dep_fwmodes[2]]
        self.ecvd_fwmodes = [self.dep_fwmodes[3], self.dep_fwmodes[0]]

    def test_aa_vrf_only_ipv6_ha_setup(self):
        self.add_segments()
        self.enableSubnetSharing_vrf(self.sps)

        self.create_label(type="wan", name='MPLS1v6', active=True, topology=0)
        self.create_label(type="wan", name='INET1v6', active=True, topology=0)
        self.create_label(type="wan", name='MPLS2v6', active=True, topology=0)
        self.create_label(type="wan", name='INET2v6', active=True, topology=0)

        self.update_ipsla_with_ipv6_dns()

        ecva_init_script = self.tb_components["SQA-AUTO27-ECVA"]["init_script"]
        ecvb_init_script = self.tb_components["SQA-AUTO27-ECVB"]["init_script"]
        ecvc_init_script = self.tb_components["SQA-AUTO27-ECVC"]["init_script"]
        ecvd_init_script = self.tb_components["SQA-AUTO27-ECVD"]["init_script"]

        ecva_init_script_line = ecva_init_script.split("\r\n")
        ecvb_init_script_line = ecvb_init_script.split("\r\n")
        ecvc_init_script_line = ecvc_init_script.split("\r\n")
        ecvd_init_script_line = ecvd_init_script.split("\r\n")

        self.allspsessions[0].execute("no system router rtr1")
        self.allspsessions[0].execute("no system router rtr2")
        self.allspsessions[0].execute("no system router rtr3")
        self.allspsessions[0].execute("no system router rtr4")

        self.allspsessions[0].execute("system router rtr1 create interface lan0 lan")
        for line in ecva_init_script_line:
            if line.startswith("system router rtr1 ip fddd:"):
                self.allspsessions[0].execute(line)

        self.allspsessions[0].execute("system router rtr2 create interface lan2 lan")
        for line in ecva_init_script_line:
            if line.startswith("system router rtr2 ip fddd:"):
                self.allspsessions[0].execute(line)

        self.allspsessions[0].execute("system router rtr3 create interface wan0 wan")
        for line in ecva_init_script_line:
            if line.startswith("system router rtr3 ip fddd:"):
                self.allspsessions[0].execute(line)

        self.allspsessions[0].execute("system router rtr4 create interface wan1 wan")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 inbound-max-bw 4000")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 outbound-max-bw 4000")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 role default")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 security-mode 0")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 segment 0")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 target-in-thres 95.000000000")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 target-out-thres 95.000000000")
        self.allspsessions[0].execute("system router rtr4 dhcpv6 vlan 0 zone 0")

        self.allspsessions[1].execute("no system router rtr1")
        self.allspsessions[1].execute("no system router rtr2")
        self.allspsessions[1].execute("no system router rtr3")

        self.allspsessions[1].execute("system router rtr1 create interface lan0 lan")
        for line in ecvb_init_script_line:
            if line.startswith("system router rtr1 ip fddd:"):
                self.allspsessions[1].execute(line)

        self.allspsessions[1].execute("system router rtr2 create interface lan2 lan")
        for line in ecvb_init_script_line:
            if line.startswith("system router rtr2 ip fddd:"):
                self.allspsessions[1].execute(line)

        self.allspsessions[1].execute("system router rtr3 create interface wan0 wan")
        for line in ecvb_init_script_line:
            if line.startswith("system router rtr3 ip fddd:"):
                self.allspsessions[1].execute(line)

        self.allspsessions[2].execute("no system router rtr1")
        self.allspsessions[2].execute("no system router rtr2")
        self.allspsessions[2].execute("no system router rtr3")
        self.allspsessions[2].execute("no system router rtr4")
        self.allspsessions[2].execute("no system router rtr5")

        self.allspsessions[2].execute("system router rtr1 create interface lan0 lan")
        for line in ecvc_init_script_line:
            if line.startswith("system router rtr1 ip fddd:"):
                self.allspsessions[2].execute(line)

        self.allspsessions[2].execute("system router rtr2 create interface lan2 lan")
        for line in ecvc_init_script_line:
            if line.startswith("system router rtr2 ip fddd:"):
                self.allspsessions[2].execute(line)

        self.allspsessions[2].execute("system router rtr3 create interface wan0 wan")
        for line in ecvc_init_script_line:
            if line.startswith("system router rtr3 ip fddd:"):
                self.allspsessions[2].execute(line)

        self.allspsessions[2].execute("system router rtr4 create interface wan1 wan"),
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 inbound-max-bw 4000")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 outbound-max-bw 4000")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 role default")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 security-mode 0")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 segment 0")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 target-in-thres 95.000000000")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 target-out-thres 95.000000000")
        self.allspsessions[2].execute("system router rtr4 dhcpv6 vlan 0 zone 0")

        self.allspsessions[2].execute("system router rtr5 create interface wan2 wan")
        for line in ecvc_init_script_line:
            if line.startswith("system router rtr5 ip fddd:"):
                self.allspsessions[2].execute(line)

        self.allspsessions[3].execute("no system router rtr1")
        self.allspsessions[3].execute("no system router rtr2")

        self.allspsessions[3].execute("system router rtr1 create interface lan0 lan")
        for line in ecvd_init_script_line:
            if line.startswith("system router rtr1 ip fddd:"):
                self.allspsessions[3].execute(line)

        self.allspsessions[3].execute("system router rtr2 create interface wan0 wan")
        for line in ecvd_init_script_line:
            if line.startswith("system router rtr2 ip fddd:"):
                self.allspsessions[3].execute(line)

        time.sleep(30)
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, label_update=True,
                                           fwmode_update=True, interfaces=self.ecva_intfs,
                                           labels=self.ecva_labels, fwmodes=self.ecva_fwmodes)

        self.update_deployment_profile_vrf(sp=self.sp2, all_update=False, label_update=True,
                                           fwmode_update=True, interfaces=self.ecvb_intfs,
                                           labels=self.ecvb_labels, fwmodes=self.ecvb_fwmodes)

        self.update_deployment_profile_vrf(sp=self.sp3, all_update=False, label_update=True,
                                           fwmode_update=True, interfaces=self.ecvc_intfs,
                                           labels=self.ecvc_labels, fwmodes=self.ecvc_fwmodes)

        self.update_deployment_profile_vrf(sp=self.sp4, all_update=False, label_update=True,
                                           fwmode_update=True, interfaces=self.ecvd_intfs,
                                           labels=self.ecvd_labels, fwmodes=self.ecvd_fwmodes)

        self.zones_eeenable()
        self.create_zones(['blue', 'red'])

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
