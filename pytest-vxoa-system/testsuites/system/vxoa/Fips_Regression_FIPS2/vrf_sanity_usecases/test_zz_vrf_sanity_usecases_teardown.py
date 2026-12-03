import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.FIPS_Regression_VRF_FIPS2,
    pytest.mark.test_zz_vrf_sanity_usecases_teardown_FIPS2
]
class TestVrfSanityUsecasesTeardownFIPS2(SystemVrfSanityUsecasesTemp, TestCase):
    """
    Clear configurations done for vrf sanity use cases.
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

    def del_acl(self):
        self.step.genInfo("Fetching Acl's")
        url="acls/"
        #self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        output1 = applianceGetBySp(url,self.sps[0])
        output2 = applianceGetBySp(url,self.sps[1])
        self.step.genInfo(output1)
        self.step.genInfo(output2)
        if len(output1)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : "+key)
                applianceRestDeleteBySp(tail_url, self.sps[0])
                time.sleep(10)
        if len(output2)>=1:
            for key,val in list(output1.items()):
                tail_url=url+key
                self.step.genInfo("deleting acl : " + key)
                applianceRestDeleteBySp(tail_url, self.sps[1])
                time.sleep(10)

    def test_zz_vrf_sanity_usecases_teardown_FIPS2(self):
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface2"][1]], vrfs=["Default"], zones=["Default"])
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(60)
        self.del_acl()
        postGmsRestSession(GmsRestURL.ZONES, {})
        post_data = {"enable": False}
        postGmsRestSession(tail_url='vrf/config/enable', post_data=post_data)