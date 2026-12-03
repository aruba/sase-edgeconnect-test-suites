import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.test_AA_suite_setup_for_ssl_vrf
]
class Test_AA_suite_setup_for_ssl_vrf(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-: Initial setup required to run ssl cases on VRF.
    This setup test file has to run only for VRF based ssl cases.
    Set non default seg to all lan interfaces of both appliances
    Enable subnet sharing for non default interface
    author: Daneswari
    """
    def setUp(self):
        self.vrf_init()
        self.default_list = ["Default", "Default"]
        # All lan interfaces to non default interface (Red)
        self.segs = [self.all_segments[0], self.all_segments[0]]
        self.ifaces = self.drive_data['lan_ifaces']

    def test_AA_suite_setup_for_ssl_vrf(self):
        self.add_segments(self.all_segments)
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segments")
        time.sleep(300) #taking time to update vrf, so with out delay while fetching vrf_ids from applince it fails sometimes, from gms it shows the added vrfs.
        #configire Deployment  page of 2 appliances.
        for app_index in range(2):
            self.update_deployment_profile_vrf(self.sps[app_index], label_update=True, zone_update=True,
                                               interfaces=self.ifaces,
                                               vrfs=self.segs, zones=self.default_list,
                                               labels=self.all_lan_labels)
        # To allow internet trafffic
        # Add security policy.: Default FWZ Red seg to Default FWZ default seg
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],
                                       src_segment=self.all_segments[0], dst_segment=self.default_list[0],
                                       priority='20001')
        self.enableSubnetSharing_vrf(self.sps)
