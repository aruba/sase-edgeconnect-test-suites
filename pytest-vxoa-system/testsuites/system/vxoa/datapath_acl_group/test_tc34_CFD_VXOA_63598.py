import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.system_test_vrf_acl_group,
    pytest.mark.service_group,
    pytest.mark.test_tc34_CFD_VXOA_63598
]
class Test34CfdVxoa63598(SystemVrfAclGroupTemp, TestCase):
    """
    VXOA-63764: Testcase to verify traffic miss match the address group rule with ZBFW. Seems reproducible only with <redacted-ip>/32
    Author: mchavda
    Category/group: acl_group, address_group
    Feature: acl group
    Supported version: 9.2.2+
    Testplan/Testcase numbers: ACL_Group_2_Testplan.xlsx/4
    Suite name: py3_VXOA_Test_System_VRF_9.1_Acl_Group
    Task escape: TE-1001
    Test steps:
    1. Configure firewall zone Trusted and Untrusted.
    2. Configure address group with dst ip <redacted-ip>
    3. update deployment profile for ecva- configure lan side zone to Trusted and wan side zone to Untrusted
    4. Create default VRF BIO and apply it.
    5. Configure security policy between Trusted and Untrusted zone to allow traffic dest to <redacted-ip>
    6. Verify traffic, dst add group and correct security policy is applied.
    7. Restore all confif and reset all flows
    """

    def init(self):
        self.interfaces = [self.dep_interfaces[2], self.dep_interfaces[1]]
        self.vrfs = ["Default", "Default"]
        self.trusted = self.all_zones[9]
        self.untrusted = self.all_zones[10]
        self.zones = [self.trusted, self.untrusted]
        self.sec_policy_prio = "10"
        self.internet_ip = (lab_credentials.get('ip_0013'))
        self.beyond9120 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0407')))
        self.beyond9220 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0414')))

    def test_tc34_CFD_VXOA_63598(self):
        if self.beyond9220:
            self.add_zones(self.zones)
            self.trusted_zone_id = self.get_zone_id_vrf(segment_name="Default", zone_name=self.trusted)
            self.untrusted_zone_id = self.get_zone_id_vrf(segment_name="Default", zone_name=self.untrusted)
            self.configureAddressGroup(name=self.dst_add_grp, includedIps=[self.internet_ip])
            self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones, zone_update=True)
            self.createBIO_vrf()
            self.applyBIO(BIO=self.BIO1, sps=[self.sp1, self.sp2])
            match = {"dst_addrgrp_groups": self.dst_add_grp}
            self.addSecurityPolicy_GMS(self.sp1, src_zone=self.trusted, dst_zone=self.untrusted, match_json=match, action="allow")
            time.sleep(100)
            self.traffic_src_sess.execute("ip route add default via {} dev eth1".format(self.tb_params['ecva-lan0']))
            self.sendallTraffic(src=self.traffic_src1, dst_type='internet', ping=True, internet_ip=(lab_credentials.get('ip_0013')))
            expected_flow_details1 = [
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.BIO1},
                {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.drive_data['ps_tunnel'][2]},
                # {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.drive_data['ps_tunnel'][2]},
                {'section': 'AVC/DNS', 'sub_section': 'ACL Groups', 'flow_field': 'Dst Address Group', 'value': self.dst_add_grp},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': "{} ({})".format(self.trusted, self.trusted_zone_id)},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': "{} ({})".format(self.untrusted, self.untrusted_zone_id)},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': "{} to {} ({}_{})".format(self.trusted, self.untrusted, self.trusted_zone_id, self.untrusted_zone_id)},
                {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': self.sec_policy_prio}]
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.internet_ip, sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details1))
        else:
            assert_true(False,("Test case is supported in " + lab_credentials.get('ip_0414') + "+"))

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def after(self):
        self.traffic_src_sess.execute("ip route del default via {} dev eth1".format(self.tb_params['ecva-lan0']))
        self.update_deployment_profile_vrf(self.sp1)
        self.deleteSecurityPolicy_vrf(policy='default', src_zone=self.trusted, dst_zone=self.untrusted,
                                      src_segment=self.vrfs[0], dst_segment=self.vrfs[0])
        self.__delZones()


