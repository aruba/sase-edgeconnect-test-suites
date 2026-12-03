import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_00_bgp_vrf_nfr_setup,
    pytest.mark.systemtest_vxoa_61799,
    pytest.mark.bgp_nfr,
    pytest.mark.systemtest_bgp_enhancements,
    pytest.mark.test_00_bgp_vrf_nfr_setup
]
class test_00_bgp_vrf_nfr_setup(SystemVxoaBGPvrf, TestCase):
    '''
    Enable segmentation(Red, Green)
    Create BIO and apply.
    Configure BGP and verify the neighbor state.

    Appliance: ECVB[BGP], ECVA
    VRs: vr4, vr5

    author: sselvarajan
    '''

    def init(self):
        self.vr_names = []
        self.tg_names = []
        self.appliance = ApMgmGlobals.getApplianceByIndex('b')
        self.appliance_2 = ApMgmGlobals.getApplianceByIndex('a')
        self.appliance_config = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_0013'))}
        self.bgp_config_red = {'asn': '100', 'rtr_id': (lab_credentials.get('ip_2386'))}
        self.bgp_ecva_vr4 = {"remote_as": 200, 'n_ip': self.tb_params['VR4-G1'],
                             'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                             'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_ecva_vr5_red = {"remote_as": 300, 'n_ip': self.tb_params['VR5-G1'],
                                 'type': 'branch', 'rtmap_inbound': 'default_rtmap_bgp_inbound_br',
                                 'rtmap_outbound': 'default_rtmap_bgp_outbound_br'}
        self.bgp_config_vr4 = ['router bgp 200', ' bgp log-neighbor-changes',
                               'redistribute connected', 'redistribute static',
                               'neighbor {} remote-as 100'.format(self.tb_params["ecvb-lan1"]), 'exit', 'exit']
        self.bgp_config_vr5_red = ['router bgp 300', ' bgp log-neighbor-changes',
                                   'redistribute connected', 'redistribute static',
                                   'neighbor {} remote-as 100'.format(self.tb_params["ecvb-lan2"]), 'exit', 'exit']
        self.vr_names = ['VR4', 'VR5']
        self.tg_names = []
        self.nh_vr4 = self.tb_params['tgb2-eth1']
        self.nh_vr6 = self.tb_params['VR6-G1']
        self.sp2_default_community = "601:101,602:102,603:103"
        self.sp2_red_community = "701:101,702:102,703:103"

    def test_00_bgp_vrf_setup(self):
        self.removeBIO()
        self.set_label()
        self.add_segments()
        self.DefaultSeg_id = self.get_segment_id(segment="Default")
        self.RedSeg_id = self.get_segment_id(segment=self.all_segments[1])
        self.BlueSeg_id = self.get_segment_id(segment=self.all_segments[0])
        self.update_deployment_profile_vrf(self.sps[0], interfaces=self.drive_data['dep_interfaces'],
                                           labels=self.drive_data['all_wan_labels'])
        self.update_deployment_profile_vrf(self.sps[1], interfaces=self.drive_data['dep_interfaces'],
                                           labels=self.drive_data['all_wan_labels'])
        self.Update_vrf_deployment(self.appliance, "lan2", self.RedSeg_id)
        self.Update_vrf_deployment(self.appliance_2, "lan1", self.RedSeg_id)
        self.enableSubnetSharing_vrf(sps=[self.sps[1], self.sps[0]])
        self.step.genStep("Adding local communities in appliance {} for both default and red segments".
                          format(self.sps[1]['name']))
        self.enableSubnetSharing_sps(sps=[self.sps[1]], vrf="Default", add_local_communities=True,
                                     local_communities=self.sp2_default_community)
        self.enableSubnetSharing_sps(sps=[self.sps[1]], vrf="Red", add_local_communities=True,
                                     local_communities=self.sp2_red_community)
        self.createBIO_vrf()
        self.applyBIO(BIO='Catchall', sps=[self.sps[0], self.sps[1]])
        self.step.genStep("Clear BGP configuration on VR")
        for vr in self.vrs:
            self.clear_bgp(VR=vr)
        self.step.genStep("Clear BGP configuration on Appliance for both default and non-default segments")
        self.DeleteBGPNeighbor(self.appliance, '')
        self.DeleteBGPNeighbor(self.appliance, '', 'Red')
        self.DisableBGP(self.appliance)
        self.DisableBGP(self.appliance, 'Red')
        self.step.genStep("Configure BGP on Default Segment")
        self.configbgp(self.appliance, **self.appliance_config)
        self.ConfigBGPNeighbour(self.appliance, **self.bgp_ecva_vr4)
        self.step.genStep('Configure BGP on Non-Default Segment: Red')
        self.configbgp(self.appliance, 'Red', **self.bgp_config_red)
        self.ConfigBGPNeighbour(self.appliance, vrfname='Red', **self.bgp_ecva_vr5_red)
        self.step.genStep("Configure BGP on VR %s" % self.vrs[0]['name'])
        self.ConfigVR(self.bgp_config_vr4, VR=self.vrs[0])
        self.show_vr_config(self.vrs[0])
        self.step.genStep("Configure BGP on VR %s" % self.vrs[1]['name'])
        self.ConfigVR(self.bgp_config_vr5_red, VR=self.vrs[1])
        self.show_vr_config(self.vrs[1])
        assert_true(self.ValidateBGPStatus(self.tb_params['VR4-G1'], appliance=self.spsessions[1],
                                           retry=20))
        assert_true(self.ValidateBGPStatus(self.tb_params['VR5-G1'], appliance=self.spsessions[1],
                                           vrf_name='Red', retry=20))
        self.step.genStep("*** Test setup completed ***")
