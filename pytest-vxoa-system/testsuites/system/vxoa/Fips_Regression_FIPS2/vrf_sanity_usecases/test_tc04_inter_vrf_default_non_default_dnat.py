import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_tc04_inter_vrf_default_non_default_dnat_FIPS2
]
class TestVrfInterVrfDefaultNonDefaultDnatFIPS2(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Testcase for inter vrf with Default segment one side and Non-default segment other side with Inter segment DNAT rule.
    author: srath
    """
    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.apply_vrf_interface3 = self.drive_data["apply_vrf_interface2"][0]
        self.apply_vrf_interface4 = self.drive_data["apply_vrf_interface2"][1]
        self.tgs_name = [self.traffic_src1, self.traffic_dst1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.dst_sess1 = self.tgs[1]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[1]['datapath_ip']
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")
        self.skip_errors = True

    def init(self):
        self.interfaces = [self.apply_vrf_interface2]
        self.interfacestlan = [self.apply_vrf_interface4]
        self.vrfs_sp1 = ["Default"]
        self.vrfs_sp2 = ["red"]
        self.zones = ["Default"]

    def test_tc04_inter_vrf_default_non_default_dnat_FIPS2(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces, vrfs=self.vrfs_sp1, zones=self.zones)
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfacestlan, vrfs=self.vrfs_sp2, zones=self.zones)
        self.addIntersegment_DNAT(src_segment=self.vrfs_sp1[0], dst_segment=self.vrfs_sp2[0], dst_ip=self.dnat_dest_ip1)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=[], udp_ports=[])
        self.check_packetloss(sps=[self.sp1], security_policy_drop=True)

